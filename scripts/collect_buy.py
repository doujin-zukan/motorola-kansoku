#!/usr/bin/env python3
"""モトローラ観測所：買取専門店群からの買取価格 初回収集（2026-12-08 再実測）。

applesama.com 掲載の買取専門店のうち「モトローラ掲載あり×通常HTTP取得可」
だった7社を対象にする。出典ごとの構造は research-sources.md 参照。

  twinkle     トゥインクルモバイル (twinkle-mobile.com)
              SSR表形式。JAN明記 → JAN直接照合。新品（未開封品）価格のみ。
  keitaispace 携帯空間 (keitaispace.co.jp)
              シリーズ別ページ。未開封/未使用価格＋中古上限（～表記）。
              JAN欄は空のため機種名＋キャリアで照合。
  linxas      リンクサス買取 (linx-as.co.jp)
              ブランドページ＋シリーズ別ページの価格表。
              新品単一値＋中古レンジ（上限を採用）。機種名＋容量＋版で照合。
  rakuen      買取楽園 (keitairakuen.com)
              WooCommerce。商品名にJAN明記 → JAN直接照合。
  mobileone   ドラゴンモバイル (mobileone.co.jp)
              メーカー別リスト。新品/中古の2価格。機種名＋容量＋キャリアで照合。
  rudeya      買取ルデヤ (kaitori-rudeya.com)
              商品個別ページにJANと買取価格（状態は商品単位）。JAN直接照合。
  guestmobile ゲストモバイル (guestmobile.jp)
              キャリア別価格表。色:JAN対応あり → JAN直接照合。
              未使用品価格＋中古品価格。

価格の保存先は prices テーブル。状態の区別は source 名で分ける:
  {shop}        新品/未開封/未使用の上限買取価格
  {shop}_used   中古の上限買取価格
"""
import html as html_mod
import os
import re
import sqlite3
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collect import fetch, record_run as _record_run, model_key, INTERVAL  # noqa: E402
import db_io  # noqa: E402

TODAY = time.strftime("%Y-%m-%d")

# ---------- 未照合の監査記録（2026-12-13 型番パース失敗PDCA） ----------
# JAN/機種名がマスターに当たらなかった商品を無言で捨てず、出典ごとの
# runs note に件数と実例（JAN・商品名）を残す。
_AUDIT_MATCHER = [None]


def _set_audit_matcher(mt):
    _AUDIT_MATCHER[0] = mt


def record_run(conn, today, source, fetched, stored, note=""):
    mt = _AUDIT_MATCHER[0]
    if mt is not None:
        note = note + mt.unmatched_note()
    return _record_run(conn, today, source, fetched, stored, note)



def unescape(s):
    return html_mod.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def yen(s):
    m = re.search(r"([0-9,]+)", s or "")
    return int(m.group(1).replace(",", "")) if m else None


# ---------- 照合ヘルパ ----------
class Matcher:
    def __init__(self, conn):
        self.reset_audit()
        self.by_jan = {}
        self.cards = []
        for code, name, part, variant in conn.execute(
                "SELECT code, name, part, variant FROM cards"):
            self.by_jan[code] = code
            self.cards.append({
                "code": code, "name": name, "part": part or "",
                "variant": variant or "", "key": model_key(name)})

    def reset_audit(self):
        self._unmatched_jans = set()
        self._unmatched_names = set()
        self._ambiguous_names = set()

    def unmatched_note(self):
        note = (" unmatched_jan=%d [%s] unmatched_name=%d [%s] "
                "ambiguous_name=%d [%s]"
                % (len(self._unmatched_jans),
                   ",".join(sorted(self._unmatched_jans)[:20]),
                   len(self._unmatched_names),
                   ";".join(sorted(self._unmatched_names)[:10]),
                   len(self._ambiguous_names),
                   ";".join(sorted(self._ambiguous_names)[:10])))
        if self._unmatched_jans or self._unmatched_names:
            print("WARN unmatched:%s" % note, file=sys.stderr, flush=True)
        self.reset_audit()
        return note

    def jan(self, jan, audit=True):
        code = self.by_jan.get(jan)
        if not code and audit:
            self._unmatched_jans.add(str(jan))
        return code

    def by_name(self, shop_name, *args, **kwargs):
        codes, amb = self._by_name(shop_name, *args, **kwargs)
        if amb:
            self._ambiguous_names.add(str(shop_name)[:80])
        elif not codes:
            self._unmatched_names.add(str(shop_name)[:80])
        return codes, amb

    def _by_name(self, shop_name, carrier=None, storage=None):
        """機種名（+キャリア+容量）で候補JANを返す。

        容量が特定できないのに複数容量の候補が残る場合は曖昧として
        空リストを返し、呼び出し側で ambiguous として数える。
        """
        key = model_key(shop_name)
        cands = [c for c in self.cards if c["key"] == key]
        if carrier:
            c2 = [c for c in cands if c["part"] == carrier]
            if c2:
                cands = c2
        if storage:
            c2 = [c for c in cands if c["variant"] == "%dGB" % storage]
            if c2:
                cands = c2
            else:
                return [], True
        variants = {c["variant"] for c in cands}
        if len(variants) > 1:
            return [], True
        return [c["code"] for c in cands], False


def storage_of(name):
    """商品名からストレージ容量(GB)を推定する。取れなければ None。"""
    m = re.search(r"(\d+)\s*GB\s*/\s*(\d+)\s*GB", name)   # 12GB/512GB
    if m:
        return int(m.group(2))
    m = re.search(r"(\d+)\s*GB\s*\+\s*(\d+)\s*GB", name)  # 8GB+128GB
    if m:
        return int(m.group(2))
    m = re.search(r"(\d+)\s*G\s*\+\s*(\d+)\s*G\b", name)  # 64G+4G (容量+RAM)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d{2,4})\s*GB", name)
    if m:
        return int(m.group(1))
    return None


def carrier_of(name):
    n = name
    if re.search(r"量販版|国内版|SIMフリー|simfree", n, re.I):
        return "SIMフリー"
    if re.search(r"ドコモ|docomo", n, re.I):
        return "NTTドコモ"
    if re.search(r"ソフトバンク|softbank", n, re.I):
        return "ソフトバンク"
    if re.search(r"\bau\b", n, re.I):
        return "au"
    return None


def save_prices(conn, rows, source):
    n = 0
    for code, price in rows:
        if not code or not price:
            continue
        conn.execute(
            "INSERT OR REPLACE INTO prices (code, source, date, price, stock)"
            " VALUES (?, ?, ?, ?, NULL)", (code, source, TODAY, price))
        n += 1
    conn.commit()
    return n


# ---------- トゥインクルモバイル ----------
def collect_twinkle(conn, mt):
    base = ("https://twinkle-mobile.com/shop/products/category/0/41/49"
            "?page=%d&pageSize=24")
    rows, fetched, seen = [], 0, set()
    for page in range(1, 8):
        h = fetch(base % page)
        time.sleep(INTERVAL)
        trs = re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S)
        page_rows = 0
        for tr in trs:
            jm = re.search(r">(\d{13})</div>", tr)
            pm = re.search(r"font-bold[^>]*>([0-9,]+)<!-- -->円", tr)
            if jm and pm:
                jan = jm.group(1)
                if jan in seen:
                    continue
                seen.add(jan)
                page_rows += 1
                code = mt.jan(jan)
                if code:
                    rows.append((code, yen(pm.group(1))))
        fetched += page_rows
        if page_rows == 0:
            break
    stored = save_prices(conn, rows, "twinkle")
    record_run(conn, TODAY, "twinkle", fetched, stored,
               "JAN直接照合。新品(未開封品)買取価格")
    return fetched, stored


# ---------- 携帯空間 ----------
KEITAISPACE_SE = [416, 417, 424, 432, 634, 842, 429, 426, 419, 418,
                  423, 420, 421, 422, 425, 430, 431, 433, 434, 637]


def collect_keitaispace(conn, mt):
    new_rows, used_rows = [], []
    fetched = amb = 0
    for se in KEITAISPACE_SE:
        h = fetch("https://www.keitaispace.co.jp/product/?se=%d" % se)
        time.sleep(INTERVAL)
        for m in re.finditer(
                r'<div class="product-card">(.*?)<div class="product-actions">',
                h, re.S):
            seg = m.group(1)
            nm = re.search(r'product-name">(.*?)</div>', seg, re.S)
            if not nm:
                continue
            name = unescape(nm.group(1))
            fetched += 1
            codes, is_amb = mt.by_name(name, carrier=carrier_of(name))
            if is_amb:
                amb += 1
                continue
            if not codes:
                continue
            newm = re.search(
                r'price_pro_news">.*?<span[^>]*>([0-9,]+)円', seg, re.S)
            usedm = re.search(
                r'price_pro_old">.*?<span[^>]*>～?([0-9,]+)円', seg, re.S)
            for code in codes:
                if newm:
                    new_rows.append((code, yen(newm.group(1))))
                if usedm:
                    used_rows.append((code, yen(usedm.group(1))))
    stored = save_prices(conn, new_rows, "keitaispace")
    stored += save_prices(conn, used_rows, "keitaispace_used")
    record_run(conn, TODAY, "keitaispace", fetched, stored,
               "機種名+キャリア照合。曖昧(複数容量) %d件は除外" % amb)
    return fetched, stored


# ---------- リンクサス買取 ----------
LINXAS_PAGES = [
    "https://linx-as.co.jp/services/brand/motorola",
    "https://linx-as.co.jp/services/brand/motorola/motog",
    "https://linx-as.co.jp/services/brand/motorola/motoe",
    "https://linx-as.co.jp/services/brand/motorola/motorolaedge",
    "https://linx-as.co.jp/services/brand/motorola/motorolarazr",
    "https://linx-as.co.jp/services/brand/motorola/motorola",
]


def collect_linxas(conn, mt):
    new_rows, used_rows = [], []
    fetched = amb = skip = 0
    seen_types = set()
    for url in LINXAS_PAGES:
        h = fetch(url)
        time.sleep(INTERVAL)
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S):
            tm = re.search(r'class="type">(.*?)</div>', tr, re.S)
            if not tm:
                continue
            typ = unescape(tm.group(1))
            sm = re.search(r'class="store">(.*?)</div>', tr, re.S)
            store = unescape(sm.group(1)) if sm else ""
            newm = re.search(r'semantic-new-price-cell.*?class="big">'
                             r"([0-9,]+)", tr, re.S)
            oldm = re.search(r'semantic-old-price-cell(.*?)</td>', tr, re.S)
            cells = [store, typ]
            if newm:
                cells.append(newm.group(1) + "円")
            if oldm:
                cells.append(unescape(oldm.group(1)))
            key = (store, typ)
            if key in seen_types:
                continue
            seen_types.add(key)
            fetched += 1
            if re.search(r"グローバル版|mineo", typ):
                skip += 1
                continue
            carrier = carrier_of(typ)
            if "全キャリア" in store or "全キャリア" in typ:
                carrier = None
            codes, is_amb = mt.by_name(
                typ, carrier=carrier, storage=storage_of(typ))
            if is_amb:
                amb += 1
                continue
            if not codes:
                continue
            price_cells = [c for c in cells if "円" in c]
            nums = []
            for c in price_cells:
                nums += [int(x.replace(",", "")) for x in
                         re.findall(r"([0-9,]+)\s*円", c)]
            if not nums:
                continue
            for code in codes:
                new_rows.append((code, nums[0]))
                if len(nums) > 1:
                    used_rows.append((code, max(nums[1:])))
    stored = save_prices(conn, new_rows, "linxas")
    stored += save_prices(conn, used_rows, "linxas_used")
    record_run(conn, TODAY, "linxas", fetched, stored,
               "機種名+容量+版で照合。曖昧 %d件・対象外版 %d件を除外" % (amb, skip))
    return fetched, stored


# ---------- 買取楽園 ----------
RAKUEN_CATS = [
    "https://www.keitairakuen.com/product-category/keitai/simfree/motorola_simfree/",
    "https://www.keitairakuen.com/product-category/keitai/softbank/motorola_sb/",
]


def collect_rakuen(conn, mt):
    rows, fetched, seen = [], 0, set()
    for cat in RAKUEN_CATS:
        for page in range(1, 4):
            url = cat if page == 1 else cat + "page/%d/" % page
            try:
                h = fetch(url)
            except Exception:
                break
            time.sleep(INTERVAL)
            titles = list(re.finditer(
                r'woocommerce-loop-product__title">(.*?)</p>', h, re.S))
            if not titles:
                break
            new_items = 0
            for tm in titles:
                it = h[tm.start():tm.start() + 3000]
                pm = re.search(r'woocommerce-Price-amount[^>]*><bdi>(.*?)</bdi>',
                               it, re.S)
                if not pm:
                    continue
                name = unescape(tm.group(1))
                jan = None
                for cand in re.findall(r"(\d{13})", unescape(it)):
                    if mt.jan(cand, audit=False):
                        jan = cand
                        break
                if not jan:
                    continue
                if jan in seen:
                    continue
                seen.add(jan)
                new_items += 1
                fetched += 1
                code = mt.jan(jan)
                if code:
                    rows.append((code, yen(pm.group(1))))
            if new_items == 0:
                break
    stored = save_prices(conn, rows, "rakuen")
    record_run(conn, TODAY, "rakuen", fetched, stored,
               "JAN直接照合(商品名内JAN)。価格は商品ページ表示価格")
    return fetched, stored


# ---------- ドラゴンモバイル ----------
# カテゴリページ (sell.html?cat3=...) は現在1商品ずつしか表示されない
# （ページネーションはコメントアウト済み）。サイト内検索
# (sell.html?cat1=140&words=...) が全商品を返すため、そちらを使う。
MOBILEONE_WORDS = ["motorola", "moto", "razr", "edge"]


def collect_mobileone(conn, mt):
    new_rows, used_rows = [], []
    fetched = amb = 0
    seen = set()
    pat = re.compile(
        r'<div class="splist">\s*JAN: ([^<]+)</div>\s*'
        r'<div class="splist1">\s*([^<]+)</div>.*?'
        r'新品</font>\s*¥([0-9,]+).*?中古</font>\s*¥([0-9,]+)', re.S)
    for word in MOBILEONE_WORDS:
        h = fetch("https://mobileone.co.jp/sell.html?cat1=140&words=%s"
                  % word)
        time.sleep(INTERVAL)
        for m in pat.finditer(h):
            jan_kw = re.sub(r"\s+", "", m.group(1))
            name = re.sub(r"\s+", " ", m.group(2)).strip()
            newp, usedp = yen(m.group(3)), yen(m.group(4))
            key = (name, newp, usedp)
            if key in seen:
                continue
            seen.add(key)
            fetched += 1
            codes = []
            if re.fullmatch(r"\d{13}", jan_kw) and mt.jan(jan_kw, audit=False):
                codes = [jan_kw]
            else:
                codes, is_amb = mt.by_name(
                    name, carrier=carrier_of(name),
                    storage=storage_of(name))
                if is_amb:
                    amb += 1
                    continue
            for code in codes:
                if newp:
                    new_rows.append((code, newp))
                if usedp:
                    used_rows.append((code, usedp))
    stored = save_prices(conn, new_rows, "mobileone")
    stored += save_prices(conn, used_rows, "mobileone_used")
    record_run(conn, TODAY, "mobileone", fetched, stored,
               "サイト内検索(words)で収集。価格0は未掲載として除外。"
               "曖昧 %d件は除外" % amb)
    return fetched, stored


# ---------- 買取ルデヤ ----------
def collect_rudeya(conn, mt):
    rows, fetched = [], 0
    ids = []
    for page in range(1, 5):
        url = ("https://kaitori-rudeya.com/category/detail/246"
               if page == 1 else
               "https://kaitori-rudeya.com/category/detail/246?page=%d" % page)
        h = fetch(url)
        time.sleep(INTERVAL)
        found = re.findall(r"/product/item/(\d+)", h)
        new_ids = [i for i in dict.fromkeys(found) if i not in ids]
        if not new_ids:
            break
        ids += new_ids
    for iid in ids:
        h = fetch("https://kaitori-rudeya.com/product/item/%s" % iid)
        time.sleep(INTERVAL)
        fetched += 1
        jm = re.search(r"JANコード\D{0,30}(\d{13})", unescape(h))
        pm = None
        lm = re.search(r'product-price-label">買取価格', h)
        if lm:
            pm = re.search(r"¥\s*([0-9,]+)",
                           unescape(h[lm.start():lm.start() + 800]))
        if not jm or not pm:
            continue
        code = mt.jan(jm.group(1))
        if code:
            rows.append((code, yen(pm.group(1))))
    stored = save_prices(conn, rows, "rudeya")
    record_run(conn, TODAY, "rudeya", fetched, stored,
               "JAN直接照合。価格は商品単位(状態は商品ページの商品状態)")
    return fetched, stored


# ---------- ゲストモバイル ----------
GUEST_PAGES = [
    "https://www.guestmobile.jp/simフリー買取価格/",
    "https://www.guestmobile.jp/simフリー買取価格旧機種/",
    "https://www.guestmobile.jp/au買取価格/",
    "https://www.guestmobile.jp/au-uq買取価格旧機種/",
    "https://www.guestmobile.jp/docomo買取価格/",
    "https://www.guestmobile.jp/nttdocomo買取価格旧機種/",
    "https://www.guestmobile.jp/sb買取価格/",
]


def collect_guestmobile(conn, mt):
    import urllib.parse
    pages = [urllib.parse.quote(u, safe=":/") for u in GUEST_PAGES]
    new_rows, used_rows = [], []
    fetched = 0
    for url in pages:
        h = fetch(url)
        time.sleep(INTERVAL)
        # Motorola セクション: 見出し行から次の見出し行まで
        secs = re.split(r'<th[^>]*colspan="2"[^>]*>', h)
        for sec in secs:
            head = unescape(sec[:200])
            if "Motorola" not in head and "モトローラ" not in head:
                continue
            for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", sec, re.S):
                cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
                if len(cells) < 4:
                    continue
                detail = unescape(cells[1])
                jans = re.findall(r"(\d{13})", detail)
                if not jans:
                    continue
                fetched += 1
                newp = yen(unescape(cells[2]))
                usedp = yen(unescape(cells[3]))
                for jan in jans:
                    code = mt.jan(jan)
                    if not code:
                        continue
                    if newp:
                        new_rows.append((code, newp))
                    if usedp:
                        used_rows.append((code, usedp))
    stored = save_prices(conn, new_rows, "guestmobile")
    stored += save_prices(conn, used_rows, "guestmobile_used")
    record_run(conn, TODAY, "guestmobile", fetched, stored,
               "JAN直接照合(色:JAN対応)。未使用品/中古品の2価格。"
               "対象ページ %d件" % len(pages))
    return fetched, stored


COLLECTORS = [
    ("twinkle", collect_twinkle),
    ("keitaispace", collect_keitaispace),
    ("linxas", collect_linxas),
    ("rakuen", collect_rakuen),
    ("mobileone", collect_mobileone),
    ("rudeya", collect_rudeya),
    ("guestmobile", collect_guestmobile),
]


def main():
    targets = sys.argv[1:] or [n for n, _ in COLLECTORS]
    conn = sqlite3.connect(db_io.DB_PATH)
    mt = Matcher(conn)
    _set_audit_matcher(mt)
    for name, fn in COLLECTORS:
        if name not in targets:
            continue
        mt.reset_audit()
        try:
            fetched, stored = fn(conn, mt)
            print("%s: fetched=%d stored=%d" % (name, fetched, stored))
        except Exception as e:
            print("%s: ERROR %r" % (name, e))
            record_run(conn, TODAY, name, 0, 0, "ERROR: %r" % e)
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
