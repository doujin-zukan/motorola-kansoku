// モトローラ観測所：機種スペック・発売時価格の対応表
// キーは generate_site.mjs の modelKey()（collect.py の model_key と同一）で
// 引く機種名。ここに無い項目は生成器が商品名からの抽出（チップ・画面・
// RAM/ストレージ）で補い、それも無い項目は空欄にする（ラベル自体を
// 出さない）。推測値は入れない。
//
// launchPrice = メーカー公式ストア等の発売時公表価格（税込・SIMフリー版）。
// 買取率の分母に使うため、裏取りできた機種だけを入れる。
// 出典メモ：
// - moto g64 5G ¥34,800 / moto g66j 5G ¥34,800：発売時公式ストア価格
//   （複数メディア・比較記事で一致を確認）
// - motorola razr 60 ¥99,800：量販店の発売時価格（12GB/512GB）
// - motorola razr 60 ultra ¥199,800：メーカー希望小売価格（発売報道）
// スペックのうち g66j は motorola.co.jp 公式製品ページの仕様ブロックで確認。
// razr 60 ultra の 4,700mAh / IP48 / FeliCa は発売報道・量販店仕様で確認。
// 重量補完（2026-12-13）：razr 60 約188g・razr 60 ultra 約199g はMotorola Japan公式比較、
// 他は国内仕様表・比較記事で一致した値。g52j系の防水は国内仕様 IP68。
export const MODEL_SPECS = {
  "moto g64 5g": {
    launchPrice: 34800,
    display: "6.5インチ FHD+（120Hz）",
    chip: "MediaTek Dimensity 7025",
    camera: "5,000万画素（OIS）＋200万画素",
    battery: 5000,
    weight: "192g",
    ip: "IP52",
    felica: true,
  },
  "moto g64y 5g": {
    // ワイモバイル版。本体仕様は moto g64 5G と同一。価格はキャリア価格のため出さない
    display: "6.5インチ FHD+（120Hz）",
    chip: "MediaTek Dimensity 7025",
    camera: "5,000万画素（OIS）＋200万画素",
    battery: 5000,
    weight: "192g",
    ip: "IP52",
    felica: true,
  },
  "moto g66j 5g": {
    launchPrice: 34800,
    display: "6.7インチ FHD+ LCD（120Hz）",
    chip: "MediaTek Dimensity 7060",
    camera: "5,000万画素",
    battery: 5200,
    weight: "約200g",
    ip: "IP68 / IP69",
    felica: true,
  },
  "moto g66y 5g": {
    // ワイモバイル版。本体仕様は moto g66j 5G と同一。価格はキャリア価格のため出さない
    display: "6.7インチ FHD+ LCD（120Hz）",
    chip: "MediaTek Dimensity 7060",
    camera: "5,000万画素",
    battery: 5200,
    weight: "約200g",
    ip: "IP68 / IP69",
    felica: true,
  },
  "moto g53j": {
    display: "6.5インチ HD+（120Hz）",
    chip: "Snapdragon 480+",
    camera: "5,000万画素＋200万画素",
    battery: 5000,
    weight: "約183g",
    ip: "IP52",
    felica: true,
  },
  "moto g52j 5g": {
    display: "6.8インチ FHD+（120Hz）",
    chip: "Snapdragon 695 5G",
    camera: "5,000万画素＋800万画素＋200万画素",
    battery: 5000,
    weight: "約206g",
    ip: "IP68",
    felica: true,
  },
  "moto g52j ii": {
    display: "6.8インチ FHD+（120Hz）",
    chip: "Snapdragon 695 5G",
    camera: "5,000万画素＋800万画素＋200万画素",
    battery: 5000,
    weight: "約206g",
    ip: "IP68",
    felica: true,
  },
  "motorola razr 60": {
    launchPrice: 99800,
    display: "6.9インチ（メイン）／3.6インチ（アウト）",
    chip: "MediaTek Dimensity 7400X",
    camera: "5,000万画素＋1,300万画素",
    battery: 4500,
    weight: "約188g",
    ip: "IP48",
    felica: true,
  },
  "motorola razr 60 ultra": {
    launchPrice: 199800,
    display: "7.0インチ（メイン）／4.0インチ（アウト）",
    chip: "Snapdragon 8 Elite",
    camera: "5,000万画素＋5,000万画素",
    battery: 4700,
    weight: "約199g",
    ip: "IP48",
    felica: true,
  },
  "motorola razr 50": {
    display: "6.9インチ（メイン）／3.6インチ（アウト）",
    chip: "MediaTek Dimensity 7300X",
    camera: "5,000万画素＋1,300万画素",
    battery: 4200,
    weight: "約188g",
    ip: "IPX8",
    felica: true,
  },
  "motorola razr 50 ultra": {
    display: "6.9インチ（メイン）／4.0インチ（アウト）",
    chip: "Snapdragon 8s Gen 3",
    camera: "5,000万画素＋5,000万画素",
    battery: 4000,
    weight: "約189g",
    ip: "IPX8",
    felica: true,
  },
  "motorola razr 40": {
    display: "6.9インチ（メイン）／1.5インチ（アウト）",
    chip: "Snapdragon 7 Gen 1",
    camera: "6,400万画素＋1,300万画素",
    battery: 4200,
    weight: "約188.6g",
    felica: true,
  },
  "motorola razr 40 ultra": {
    display: "6.9インチ（メイン）／3.6インチ（アウト）",
    chip: "Snapdragon 8+ Gen 1",
    camera: "1,200万画素＋1,300万画素",
    battery: 3800,
    weight: "約188g",
    felica: true,
  },
  "motorola edge 50 pro": {
    display: "6.7インチ（144Hz）",
    chip: "Snapdragon 7 Gen 3",
    camera: "5,000万画素＋1,300万画素＋1,000万画素",
    battery: 4500,
    weight: "約186g",
    ip: "IP68",
    felica: true,
  },
  "motorola edge 60 pro": {
    display: "6.7インチ（120Hz）",
    chip: "MediaTek Dimensity 8350",
    camera: "5,000万画素＋5,000万画素＋1,000万画素",
    battery: 6000,
    weight: "約184g",
    ip: "IP68 / IP69",
    felica: true,
  },
  "motorola edge 40": {
    display: "6.55インチ（144Hz）",
    chip: "MediaTek Dimensity 8020",
    camera: "5,000万画素＋1,300万画素",
    battery: 4400,
    weight: "約171g",
    ip: "IP68",
    felica: true,
  },
  "moto g100": { fiveG: true, battery: 5000, weight: "215g" },
  "moto e32s": {
    battery: 5000,
    weight: "185g",
  },
  "moto e6s": {
    battery: 3000,
    weight: "160g",
  },
  "moto e7": {
    battery: 4000,
    weight: "180g",
  },
  "moto e7 power": {
    battery: 5000,
    weight: "200g",
  },
  "moto g pro": {
    battery: 4000,
    weight: "192g",
  },
  "moto g05": {
    battery: 5200,
    weight: "188.8g",
  },
  "moto g06": {
    battery: 5200,
    weight: "194g",
  },
  "moto g10": {
    battery: 5000,
    weight: "200g",
  },
  "moto g30": {
    battery: 5000,
    weight: "200g",
  },
  "moto g13": {
    battery: 5000,
    weight: "183.5g",
  },
  "moto g24": {
    battery: 5000,
    weight: "181g",
  },
  "moto g31": {
    battery: 5000,
    weight: "181g",
  },
  "moto g32": {
    battery: 5000,
    weight: "184g",
  },
  "moto g37j": {
    battery: 5200,
    weight: "194g",
  },
  "moto g50 5g": {
    battery: 5000,
    weight: "206g",
  },
  "moto g52j 5g special": {
    battery: 5000,
    weight: "206g",
  },
  "moto g53y 5g": {
    battery: 5000,
    weight: "183g",
  },
  "moto g7": {
    battery: 3000,
    weight: "172g",
  },
  "moto g7 plus": {
    battery: 3000,
    weight: "176g",
  },
  "moto g7 power": {
    battery: 5000,
    weight: "193g",
  },
  "moto g8": {
    battery: 4000,
    weight: "188.3g",
  },
  "moto g8 plus": {
    battery: 4000,
    weight: "188g",
  },
  "moto g8 power": {
    battery: 5000,
    weight: "197g",
  },
  "moto g8 power lite": {
    battery: 5000,
    weight: "200g",
  },
  "moto g9 play": {
    battery: 5000,
    weight: "200g",
  },
  "moto z3 play": {
    battery: 3000,
    weight: "156g",
  },
  "motorola edge 30 pro": {
    battery: 4800,
    weight: "196g",
  },
  "motorola edge 40 neo": {
    battery: 5000,
    weight: "170g",
  },
  "motorola edge 50s pro": {
    battery: 4500,
    weight: "186g",
  },
  "motorola edge 60": {
    battery: 5200,
    weight: "179g",
  },
  "motorola edge 60s pro": {
    battery: 5000,
    weight: "184g",
  },
  "motorola edge 70 fusion": {
    battery: 7000,
    weight: "193g",
  },
  "motorola edge20": {
    battery: 4000,
    weight: "163g",
  },
  "motorola edge20 fusion": {
    battery: 5000,
    weight: "185g",
  },
  "motorola razr 40s": {
    battery: 4200,
    weight: "189g",
  },
  "motorola razr 50d": {
    battery: 4000,
    weight: "187g",
  },
  "motorola razr 50s": {
    battery: 4200,
    weight: "188g",
  },
  "motorola razr 60d": {
    battery: 4500,
    weight: "190g",
  },
  "motorola razr 60s": {
    battery: 4500,
    weight: "190g",
  },
  "motorola razr fold": {
    battery: 6000,
    weight: "243g",
  },
  "razr 5g": {
    battery: 2800,
    weight: "192g",
  },
};
