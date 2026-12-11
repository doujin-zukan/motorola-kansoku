#!/usr/bin/env python3
"""モトローラ観測所フェーズ1収集。

出典（2026-12-08 実測）:
  - master: ソフマップ買取「ラクウル」(raku-uru.sofmap.com) の
    motorola 検索。全118商品を JAN 単位でマスター化する。
    買取価格は画像化されているため価格は取らない（マスター専用）。
  - furima: Yahoo!フリマ (paypayfleamarket.yahoo.co.jp) の出品中
    相場。既存観測所と同じ埋め込み JSON 正規表現で抽出する。

買取価格のテキスト出典は現時点で無し（イオシス/ゲオ/モバゾウ/
ムスビーは 403、ラクウルは価格画像化、じゃんぱらはメンテナンス中）。
"""
import html as html_mod
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE, "data", "kansoku.db")
RAW_DIR = os.path.join(BASE, "data", "raw")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
INTERVAL = 1.2

SCHEMA = """
CREATE TABLE IF NOT EXISTS cards (
  code TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  rarity TEXT,
  series TEXT,
  series_name TEXT,
  card_code TEXT,
  part TEXT,
  parallel INTEGER NOT NULL DEFAULT 0,
  variant TEXT,
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  image_url TEXT
);
CREATE TABLE IF NOT EXISTS prices (
  code TEXT NOT NULL,
  source TEXT NOT NULL,
  date TEXT NOT NULL,
  price INTEGER,
  stock INTEGER,
  PRIMARY KEY (code, source, date)
);
CREATE TABLE IF NOT EXISTS furima_stats (
  code TEXT NOT NULL,
  date TEXT NOT NULL,
  mean INTEGER,
  median INTEGER,
  count INTEGER NOT NULL,
  min INTEGER,
  PRIMARY KEY (code, date)
);
CREATE TABLE IF NOT EXISTS runs (
  date TEXT NOT NULL,
  source TEXT NOT NULL,
  fetched INTEGER NOT NULL,
  stored INTEGER NOT NULL,
  note TEXT,
  PRIMARY KEY (date, source)
);
"""


def fetch(url, timeout=40):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "ja"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def record_run(conn, today, source, fetched, stored, note=""):
    conn.execute(
        "INSERT OR REPLACE INTO runs (date, source, fetched, stored, note)"
        " VALUES (?, ?, ?, ?, ?)", (today, source, fetched, stored, note))
    conn.commit()


# ---------- ラクウル（マスター） ----------
RAKUURU_PART = ("https://raku-uru.sofmap.com/search/contents/"
                "product_list_part.aspx?gid=&pno=%d&keyword=%s"
                "&product_type=ALL&dispcnt=24"
                "&order_by=ORDERLY_DISPLAY_DESC&image=only")
# "motorola" ではメーカー名がキャリア名義のワイモバイル版
# （moto g64y / g53y 等）が漏れるため、型番キーワードでも拾う
RAKUURU_KEYWORDS = ("motorola", "moto g64y", "moto g53y", "moto g66y")
NON_PHONE_WORDS = ("buds", "watch", "バンド", "ケース", "カバー",
                   "イヤホン", "充電器", "アダプタ", "タグ", "tag")


def parse_rakuuru_page(h):
    """商品ブロック [{jan, rsku, name, maker, release, image}] を返す。"""
    out = []
    for m in re.finditer(
            r'product_detail\.aspx\?rsku=(\d+)&(?:amp;)?jan=(\d+)', h):
        rsku, jan = m.group(1), m.group(2)
        seg = h[m.start():m.start() + 2500]
        name_m = re.search(r'class="product_name">([^<]+)</h4>', seg)
        maker_m = re.search(r'class="result_maker">([^<]*)</p>', seg)
        date_m = re.search(r'発売日：([0-9/]+)', seg)
        img_m = re.search(r'src="(https?://[^"]*product/[^"]+)"', seg)
        name = html_mod.unescape(name_m.group(1)).strip() if name_m else ""
        name = name.replace("　", " ")
        out.append({
            "jan": jan, "rsku": rsku, "name": name,
            "maker": maker_m.group(1).strip() if maker_m else "",
            "release": date_m.group(1) if date_m else "",
            "image": img_m.group(1) if img_m else None,
        })
    seen = {}
    for p in out:
        if p["name"]:
            seen[p["jan"]] = p
    return list(seen.values())


CARRIER_RE = re.compile(r"^【([^】]+)】\s*")


def split_product_name(name):
    """【SIMフリー】moto g64 5G ... PB2G0000JP → 各要素に分解する。"""
    carrier = ""
    m = CARRIER_RE.match(name)
    if m:
        carrier = m.group(1)
        name = name[m.end():].strip()
    storage = ""
    sm = re.search(r"メモリ/ストレージ：\S+?/(\d+)(GB|TB)", name)
    if sm:
        storage = sm.group(1) + sm.group(2)
    model_code = ""
    cm = re.search(r"\b([A-Z]{2,}[A-Z0-9]*\d[A-Z0-9-]*|XT\d{4}-\d|MOSA\w+|"
                   r"DOMO\w+)\s*$", name)
    if cm:
        model_code = cm.group(1)
    return carrier, storage, model_code


MODEL_PATTERNS = [
    r"motorola\s+edge\s?\d+s\s+pro",          # edge 50s pro / 60s pro
    r"motorola\s+edge\s?\d+\s*(?:neo|pro|fusion|ultra)?",
    r"motorola\s+razr\s+\d+\s+ultra",
    r"motorola\s+razr\s+\d+[a-z]\b",          # razr 50d / 60d
    r"motorola\s+razr\s+\d+s\b",              # razr 40s / 50s / 60s
    r"motorola\s+razr\s+\d+",
    r"motorola\s+razr\s+fold",
    r"razr\s+5g",
    r"moto\s+g\d{3}[a-z]?",                  # g100（3桁を2桁より先に）
    r"moto\s+g\d{2}[a-z]?\s+ii",             # g52j II
    r"moto\s+g\d{2}[a-z]?\s*(?:5g)?\s*(?:special)?",
    r"moto\s+g\d{2}[a-z]?\s*(?:5g)?",
    r"moto\s+g\d\s*(?:power lite|plus|power|pro|play|lite)?",
    r"moto\s+g\s+pro",
    r"moto\s+e\d+[a-z]?\s*(?:power)?",
    r"moto\s+z\d+\s*play",
]


def model_key(name):
    """フリマ照合・機種同定用の機種名キー（色・容量・チップ名を除く）。"""
    s = name
    m = CARRIER_RE.match(s)
    if m:
        s = s[m.end():].strip()
    s = re.sub(r"^(MOSA\w+|DOMO\w+)\s+", "", s)
    low = s.lower().replace("razer", "razr")
    for pat in MODEL_PATTERNS:
        mm = re.search(pat, low)
        if mm:
            key = re.sub(r"\s+", " ", mm.group(0)).strip()
            if key == "motorola razr 5g":
                key = "razr 5g"
            return key
    return re.sub(r"\s+", " ", low.split("  ")[0]).strip()


def series_of(key):
    if "razr" in key:
        return "razr", "motorola razr"
    if "edge" in key:
        return "edge", "motorola edge"
    if re.search(r"moto\s*g", key):
        return "g", "moto g"
    if re.search(r"moto\s*e", key):
        return "e", "moto e"
    if re.search(r"moto\s*z", key):
        return "z", "moto z"
    return "other", "motorola"


def collect_master(conn, today):
    products = []
    for kw in RAKUURU_KEYWORDS:
        for pno in range(1, 7):
            url = RAKUURU_PART % (pno, urllib.parse.quote(kw))
            try:
                h = fetch(url)
            except Exception as e:
                print("rakuuru: kw=%r page %d FAILED %s" % (kw, pno, e),
                      flush=True)
                break
            page_products = parse_rakuuru_page(h)
            print("rakuuru: kw=%r page %d -> %d products"
                  % (kw, pno, len(page_products)), flush=True)
            if not page_products:
                break
            products.extend(page_products)
            time.sleep(INTERVAL)
    uniq = {p["jan"]: p for p in products}
    products = list(uniq.values())
    phones = [p for p in products
              if not any(w in p["name"].lower() for w in NON_PHONE_WORDS)]
    stored = 0
    for p in phones:
        carrier, storage, mcode = split_product_name(p["name"])
        key = model_key(p["name"])
        series, series_name = series_of(key)
        conn.execute(
            "INSERT INTO cards (code, name, rarity, series, series_name,"
            " card_code, part, parallel, variant, first_seen, last_seen,"
            " image_url) VALUES (?, ?, NULL, ?, ?, ?, ?, 0, ?, ?, ?, ?)"
            " ON CONFLICT(code) DO UPDATE SET name=excluded.name,"
            " last_seen=excluded.last_seen, image_url=excluded.image_url",
            (p["jan"], p["name"], series, series_name, mcode, carrier,
             storage, today, today, p["image"]))
        stored += 1
    conn.commit()
    os.makedirs(RAW_DIR, exist_ok=True)
    with open(os.path.join(RAW_DIR, "rakuuru_products.json"), "w",
              encoding="utf-8") as f:
        json.dump(phones, f, ensure_ascii=False, indent=1)
    record_run(conn, today, "master_rakuuru", len(products), stored,
               "phones=%d (excluded non-phone %d)"
               % (len(phones), len(products) - len(phones)))
    print("master: fetched=%d stored=%d" % (len(products), stored),
          flush=True)
    return phones


# ---------- Yahoo!フリマ ----------
FURIMA_SEARCH = "https://paypayfleamarket.yahoo.co.jp/search/"
ACCESSORY_WORDS = ("ケース", "フィルム", "ガラス", "カバー", "充電器",
                   "ケーブル", "バンド", "ストラップ", "イヤホン", "保護",
                   "レンズ", "スタンド", "シール", "スキン", "アダプタ",
                   "ホルダー", "ポーチ", "リング")


def furima_search(keyword, backoff_idx=0):
    url = FURIMA_SEARCH + urllib.parse.quote(keyword)
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "ja"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            h = r.read().decode("utf-8", errors="ignore")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return []
        if e.code == 429 and backoff_idx < 3:
            wait = 20 * (backoff_idx + 1)
            print("furima: 429, backoff %ds" % wait, flush=True)
            time.sleep(wait)
            return furima_search(keyword, backoff_idx + 1)
        raise
    items = {}
    for im in re.finditer(
            r'\{"id":"(z\d+)","title":"((?:[^"\\]|\\.)*)","price":(\d+)',
            h):
        title = im.group(2)
        if "\\u" in title:
            title = title.encode().decode("unicode_escape",
                                          errors="ignore")
        items[im.group(1)] = (title, int(im.group(3)))
    return [(i, t, p) for i, (t, p) in items.items()]


# フリマ表記ゆれの別名（カード名には無いがフリマ表記にある形）
MODEL_ALIASES = {"moto g52j ii": ["moto g52j 5g ii"]}


def collect_furima(conn, today):
    cards = conn.execute("SELECT code, name FROM cards").fetchall()
    by_model = {}
    for code, name in cards:
        by_model.setdefault(model_key(name), []).append(code)
    models = sorted(by_model.keys())
    print("furima: %d models" % len(models), flush=True)
    # 照合キー（別名込み）を長い順に
    match_keys = []
    for mk in models:
        match_keys.append(mk)
        match_keys.extend(MODEL_ALIASES.get(mk, []))
    match_keys.sort(key=len, reverse=True)
    key_owner = {}
    for mk in models:
        key_owner[mk] = mk
        for a in MODEL_ALIASES.get(mk, []):
            key_owner[a] = mk
    stored_cards = 0
    total_items = 0
    for q in models:
        items = []
        for query in [q] + MODEL_ALIASES.get(q, []):
            try:
                items.extend(furima_search(query))
            except Exception as e:
                print("furima: query %r FAILED %s" % (query, e), flush=True)
            time.sleep(INTERVAL)
        items = list({i: (i, t, p) for i, t, p in items}.values())
        total_items += len(items)
        sel = []
        for _id, title, price in items:
            t = re.sub(r"[\s　]", "", title.lower())
            if any(w in title for w in ACCESSORY_WORDS):
                continue
            owner = None
            for mk in match_keys:
                if re.sub(r"[\s　]", "", mk) in t:
                    owner = key_owner[mk]
                    break
            if owner != q:
                continue
            sel.append(price)
        if not sel:
            print("furima: %r items=%d matched=0" % (q, len(items)),
                  flush=True)
            time.sleep(INTERVAL)
            continue
        mean = round(statistics.mean(sel))
        median = int(statistics.median(sel))
        lowest = min(sel)
        for code in by_model[q]:
            conn.execute(
                "INSERT OR REPLACE INTO furima_stats"
                " (code, date, mean, median, count, min)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (code, today, mean, median, len(sel), lowest))
            conn.execute(
                "INSERT OR REPLACE INTO prices"
                " (code, source, date, price, stock)"
                " VALUES (?, 'furima', ?, ?, NULL)", (code, today, median))
            stored_cards += 1
        conn.commit()
        print("furima: %r items=%d matched=%d median=%d -> %d cards"
              % (q, len(items), len(sel), median, len(by_model[q])),
              flush=True)
        time.sleep(INTERVAL)
    record_run(conn, today, "furima", total_items, stored_cards,
               "models=%d" % len(models))


def main():
    import sqlite3
    today = time.strftime("%Y-%m-%d")
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    # 既存DB（min列追加前のダンプから復元されたもの）への移行
    cols = [r[1] for r in conn.execute("PRAGMA table_info(furima_stats)")]
    if cols and "min" not in cols:
        conn.execute("ALTER TABLE furima_stats ADD COLUMN min INTEGER")
        conn.commit()
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "master"):
        collect_master(conn, today)
    if which in ("all", "furima"):
        collect_furima(conn, today)
    if which in ("all", "sale"):
        # 販売出典追加（にこスマ／ラクマ／ヤフオク）。失敗しても本体は続行
        try:
            import collect_sale
            collect_sale.collect_sale(conn, today)
        except Exception as e:
            print("sale: FAILED %s" % e, flush=True)
    n = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
    p = conn.execute(
        "SELECT COUNT(DISTINCT code) FROM prices").fetchone()[0]
    print("DB: cards=%d priced_cards=%d" % (n, p), flush=True)
    conn.close()


if __name__ == "__main__":
    main()
