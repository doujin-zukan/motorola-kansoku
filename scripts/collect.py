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
INTERVAL = 3.0  # 2026-12-18 フリマ429対策で1.2秒から拡大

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


def parse_rakuuru_page(h, stats=None):
    """商品ブロック [{jan, rsku, name, maker, release, image}] を返す。

    パース失敗（商品名が取れない等）は無言で捨てず stats["dropped"] に
    JAN を集計する（2026-12-13 型番パース失敗PDCA・ラブカ同型対策）。
    """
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
            if len(p["jan"]) != 13 and stats is not None:
                stats.setdefault("bad_jan", []).append(p["jan"])
            seen[p["jan"]] = p
        elif stats is not None:
            stats.setdefault("dropped", []).append(p["jan"])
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


def model_key_matched(name):
    """(機種キー, 既知パターンに一致したか) を返す。

    未知の新シリーズ名はフォールバックキーで収録自体は続けるが、
    呼び出し側で警告・runs記録できるよう matched=False を返す
    （無言で別機種に合流させない・2026-12-13 PDCA）。
    """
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
            # "edge20" と "edge 20" を同一機種に寄せる（表記ゆれ吸収）
            key = re.sub(r"\bedge(\d)", r"edge \1", key)
            if key == "motorola razr 5g":
                key = "razr 5g"
            return key, True
    return re.sub(r"\s+", " ", low.split("  ")[0]).strip(), False


def model_key(name):
    """フリマ照合・機種同定用の機種名キー（色・容量・チップ名を除く）。"""
    return model_key_matched(name)[0]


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
    stats = {}
    truncated = []
    for kw in RAKUURU_KEYWORDS:
        for pno in range(1, 7):
            url = RAKUURU_PART % (pno, urllib.parse.quote(kw))
            try:
                h = fetch(url)
            except Exception as e:
                print("rakuuru: kw=%r page %d FAILED %s" % (kw, pno, e),
                      flush=True)
                break
            page_products = parse_rakuuru_page(h, stats)
            print("rakuuru: kw=%r page %d -> %d products"
                  % (kw, pno, len(page_products)), flush=True)
            if pno == 6 and len(page_products) >= 24:
                # 最終ページが満杯＝打ち切りで取りこぼしている可能性
                truncated.append(kw)
            if not page_products:
                break
            products.extend(page_products)
            time.sleep(INTERVAL)
            if len(page_products) < 24:
                break  # 最終ページ（次ページは500になる）
    uniq = {p["jan"]: p for p in products}
    products = list(uniq.values())
    phones = [p for p in products
              if not any(w in p["name"].lower() for w in NON_PHONE_WORDS)]
    excluded = [p for p in products if p not in phones]
    unknown = [p for p in phones if not model_key_matched(p["name"])[1]]
    for p in unknown:
        print("WARN master: unknown model pattern jan=%s name=%r"
              % (p["jan"], p["name"]), file=sys.stderr, flush=True)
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
            " series=excluded.series, series_name=excluded.series_name,"
            " card_code=excluded.card_code, part=excluded.part,"
            " variant=excluded.variant,"
            " last_seen=excluded.last_seen, image_url=excluded.image_url",
            (p["jan"], p["name"], series, series_name, mcode, carrier,
             storage, today, today, p["image"]))
        stored += 1
    conn.commit()
    os.makedirs(RAW_DIR, exist_ok=True)
    with open(os.path.join(RAW_DIR, "rakuuru_products.json"), "w",
              encoding="utf-8") as f:
        json.dump(phones, f, ensure_ascii=False, indent=1)
    def _detail(items):
        return ";".join("%s:%s" % (p["jan"], p["name"][:60])
                        for p in items[:20])
    note = ("phones=%d excluded_nonphone=%d [%s] unknown_model=%d [%s] "
            "parse_dropped=%d [%s] bad_jan=%d [%s] truncated_kw=[%s]"
            % (len(phones), len(excluded), _detail(excluded),
               len(unknown), _detail(unknown),
               len(stats.get("dropped", [])),
               ",".join(stats.get("dropped", [])[:20]),
               len(stats.get("bad_jan", [])),
               ",".join(stats.get("bad_jan", [])[:20]),
               ",".join(truncated)))
    if truncated or stats.get("dropped"):
        print("WARN master: %s" % note, file=sys.stderr, flush=True)
    record_run(conn, today, "master_rakuuru", len(products), stored, note)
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
            wait = 60 * (backoff_idx + 1)  # 2026-12-18 429時の待機を延長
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
    excl = {"accessory": 0, "other_model": 0}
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
                excl["accessory"] += 1
                continue
            owner = None
            for mk in match_keys:
                if re.sub(r"[\s　]", "", mk) in t:
                    owner = key_owner[mk]
                    break
            if owner != q:
                excl["other_model"] += 1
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
               "models=%d excl=%s" % (len(models), excl))


# ---------- 機種画像の自前配信 (selfhost_all, 2026-12-13) ----------
# カード系観測所の方式に準拠。複合キー同定: 保存名は JAN(code) で、
# JAN は機種名+型番(card_code)+キャリア+色/容量を一意に指す。
# 型番単独では扱わない。取得元 image_url はラクウル商品ブロックで
# 商品名と紐付けて保存されたものだけを使うが、実測で別機種の画像
# URL が混入していた (例 Xperia 1 VIII に 1 VII の画像) ため検証する:
#  - URL のファイル名 stem が自分の JAN (または JAN_枝番) なら一致。
#  - stem が別 JAN の場合は、その JAN の商品名から model_key() で
#    機種を同定し、自分の機種と一致する場合のみ採用 (キャリア違い等)。
#  - stem が DB に無い / 別機種の場合は載せず未取得に倒す。
#  - 同一画像が兄弟機種 (Pixel Pro/XL等) で共用されるのは出典の
#    正規仕様のため除外しない (件数のみ記録)。同定は上記stem検証。
# WebP quality=88・解像度維持 (巨大原画のみ長辺1200px上限)。
# 保存は assets/model-img/<JAN>.webp。DB の image_url は取得元として
# 残し、生成器が自前画像を優先・無ければ検証済み外部URLへ倒す。
# Actions では保存画像をその場で commit/push する (ワークフローの
# git add 対象外でも翌日消えないため。失敗しても収集は止めない)。

_MODEL_IMG_DIR = os.path.join(BASE, "assets", "model-img")
_GENERIC_MARKERS = ("coming-soon", "coming_soon", "noimage", "no-image",
                    "no_image", "placeholder")


def _ensure_pillow():
    try:
        from PIL import Image  # noqa: F401
        return True
    except ImportError:
        pass
    import subprocess
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                        "pillow"], timeout=300, check=True)
        from PIL import Image  # noqa: F401
        return True
    except Exception as e:
        print("selfhost_all: Pillow unavailable (%s), skipped" % e,
              file=sys.stderr)
        return False


def _image_stem(url):
    fn = str(url or "").split("?")[0].rstrip("/").rsplit("/", 1)[-1]
    return fn.rsplit(".", 1)[0] if "." in fn else fn


def _validated_image_url(code, name, url, by_code):
    """取得元と機種が一致すると確認できた URL だけ返す。"""
    if not url or not str(url).startswith("http"):
        return None
    if any(m in str(url).lower() for m in _GENERIC_MARKERS):
        return None
    stem = _image_stem(url)
    if stem == code or stem.startswith(str(code) + "_"):
        return url
    src = by_code.get(stem)
    if src and model_key(src[1]) == model_key(name):
        return url
    return None


def _fetch_encode(task):
    code, name, url = task
    import hashlib
    import io
    try:
        req = urllib.request.Request(
            urllib.parse.quote(url, safe=":/?&=%#"),
            headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = resp.read()
    except Exception as e:
        return task, "unresolved", {"last": getattr(e, "code", None)
                                     or str(e)[:60]}
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return task, "unresolved", {"last": "not-image"}
    w, h = im.size
    if w < 100 or h < 100 or not (0.4 <= w / h <= 2.5):
        return task, "unresolved", {"last": "bad-size %dx%d" % (w, h)}
    digest = hashlib.sha256(data).hexdigest()
    if im.format == "WEBP" and len(data) <= 130000:
        return task, "ok", {"data": data, "w": w, "h": h, "sha": digest}
    rgb = im.convert("RGB")
    if max(rgb.size) > 1200:
        r = 1200 / max(rgb.size)
        rgb = rgb.resize((int(rgb.width * r), int(rgb.height * r)),
                         Image.LANCZOS)
    buf = io.BytesIO()
    rgb.save(buf, "WEBP", quality=88, method=4)
    return task, "ok", {"data": buf.getvalue(), "w": w, "h": h,
                         "sha": digest}


def _git_commit_assets():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    if os.environ.get("SELFHOST_NO_GIT_COMMIT"):
        return
    import subprocess

    def run(*a):
        return subprocess.run(a, cwd=BASE, capture_output=True,
                              text=True, timeout=1800)
    try:
        run("git", "config", "user.name", "github-actions[bot]")
        run("git", "config", "user.email",
            "41898282+github-actions[bot]@users.noreply.github.com")
        run("git", "add", "assets/model-img")
        if run("git", "diff", "--cached", "--quiet").returncode == 0:
            return
        r = run("git", "commit", "-m", "selfhost model images (auto)")
        if r.returncode != 0:
            print("selfhost_all: git commit failed: %s"
                  % (r.stdout + r.stderr)[-500:], file=sys.stderr)
            return
        run("git", "pull", "--rebase", "origin", "main")
        r = run("git", "push", "origin", "HEAD:main")
        print("selfhost_all: git push assets rc=%d" % r.returncode,
              flush=True)
        if r.returncode != 0:
            print((r.stdout + r.stderr)[-500:], file=sys.stderr)
    except Exception as e:
        print("selfhost_all: git commit/push failed (%s)" % e,
              file=sys.stderr)


def selfhost_all(conn, today):
    if not _ensure_pillow():
        return 0
    rows = list(conn.execute(
        "SELECT code, name, image_url FROM cards ORDER BY code"))
    by_code = {r[0]: r for r in rows}
    tasks, kept, rejected = [], 0, []
    for code, name, url in rows:
        fn = os.path.join(_MODEL_IMG_DIR, str(code) + ".webp")
        if os.path.exists(fn) or os.path.exists(fn + ".b64"):
            kept += 1
            continue
        vurl = _validated_image_url(code, name, url, by_code)
        if not vurl:
            if url:
                rejected.append((code, name, url))
            continue
        tasks.append((code, name, vurl))
    print("selfhost_all: targets=%d kept=%d rejected=%d"
          % (len(tasks), kept, len(rejected)), flush=True)
    for code, name, url in rejected[:50]:
        print("selfhost_all: rejected(mismatch/unknown) %s %s %s"
              % (code, name, url), file=sys.stderr)
    os.makedirs(_MODEL_IMG_DIR, exist_ok=True)
    results, unresolved = [], []
    from concurrent.futures import ThreadPoolExecutor, as_completed
    workers = int(os.environ.get("SELFHOST_WORKERS") or 6)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_fetch_encode, t) for t in tasks]
        for fut in as_completed(futs):
            task, status, payload = fut.result()
            if status != "ok":
                unresolved.append((task[0], task[1], payload.get("last")))
            else:
                results.append((task, payload))
    # 同一バイト列が複数機種に跨る件数 (兄弟機種の共用は正規のため
    # 除外はしない。同定の根拠は stem 検証)
    hash_models = {}
    for (code, name, _url), payload in results:
        hash_models.setdefault(payload["sha"], set()).add(model_key(name))
    dup_hash = sum(1 for (code, name, _url), payload in results
                   if len(hash_models[payload["sha"]]) > 1)
    saved = 0
    for (code, name, _url), payload in results:
        path = os.path.join(_MODEL_IMG_DIR, str(code) + ".webp")
        with open(path, "wb") as f:
            f.write(payload["data"])
        saved += 1
    for code, name, why in unresolved[:50]:
        print("selfhost_all: unresolved %s %s (%s)" % (code, name, why),
              file=sys.stderr)
    note = ("saved=%d kept=%d unresolved=%d dup_hash=%d rejected=%d"
            % (saved, kept, len(unresolved), dup_hash, len(rejected)))
    try:
        conn.execute(
            """INSERT INTO runs (date, source, fetched, stored, note)
               VALUES (?, 'selfhost_all', ?, ?, ?)
               ON CONFLICT(date, source) DO UPDATE SET
                 fetched = excluded.fetched,
                 stored = excluded.stored, note = excluded.note""",
            (today, len(tasks), saved, note))
        conn.commit()
    except Exception:
        pass
    print("selfhost_all: " + note, flush=True)
    if saved:
        _git_commit_assets()
    return saved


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
    if which in ("all", "selfhost"):
        try:
            selfhost_all(conn, today)
        except Exception as e:
            print("selfhost_all: FAILED %s" % e, flush=True)
    n = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
    p = conn.execute(
        "SELECT COUNT(DISTINCT code) FROM prices").fetchone()[0]
    print("DB: cards=%d priced_cards=%d" % (n, p), flush=True)
    conn.close()


if __name__ == "__main__":
    main()
