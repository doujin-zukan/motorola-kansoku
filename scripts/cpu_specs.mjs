// CPU・モデム比較データ（2026-12-12 社長指示で追加）
// 搭載SoCは日本国内モデルの公表仕様に基づく対応表。裏取りできない機種は入れない（空欄）。
// Geekbench 6 スコアは NanoReview「Smartphone Processors Ranking」のSoC平均値
// （シングル/マルチ、2026-12-12取得 https://nanoreview.net/en/soc-list/rating ）。
// 機種・冷却・ファームウェアで実測は前後する。出典に無いSoCはスコア空欄。
// モデム名・理論最大下り速度はSoCベンダーの公表仕様。対応バンド・実速度は
// キャリアモデルと回線条件で変わるため、バンド一覧は載せない。
export const CPU_SPECS = {
 "motorola-edge-70-fusion": {
  "chip": "Snapdragon 7s Gen 3",
  "gbSingle": 1161,
  "gbMulti": 3390,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "motorola-razr-fold": {
  "chip": "Snapdragon 8 Gen 5",
  "gbSingle": 2833,
  "gbMulti": 9119,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "moto-g37j": {
  "chip": "MediaTek Dimensity 6300",
  "gbSingle": 771,
  "gbMulti": 1980,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.3
 },
 "moto-g06": {
  "chip": "MediaTek Helio G81 Extreme",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "motorola-edge-60": {
  "chip": "MediaTek Dimensity 7400",
  "gbSingle": 1061,
  "gbMulti": 3185,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-razr-60-ultra": {
  "chip": "Snapdragon 8 Elite",
  "gbSingle": 3013,
  "gbMulti": 9287,
  "modem": "Snapdragon X80 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "motorola-razr-60": {
  "chip": "MediaTek Dimensity 7400X",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-razr-60d": {
  "chip": "MediaTek Dimensity 7400X",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-razr-60s": {
  "chip": "MediaTek Dimensity 7400X",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-edge-60s-pro": {
  "chip": "MediaTek Dimensity 8350",
  "gbSingle": 1398,
  "gbMulti": 4313,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "moto-g66j-5g": {
  "chip": "MediaTek Dimensity 7060",
  "gbSingle": 1037,
  "gbMulti": 2386,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "moto-g66y-5g": {
  "chip": "MediaTek Dimensity 7060",
  "gbSingle": 1037,
  "gbMulti": 2386,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "motorola-edge-60-pro": {
  "chip": "MediaTek Dimensity 8350",
  "gbSingle": 1398,
  "gbMulti": 4313,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "moto-g05": {
  "chip": "MediaTek Helio G81 Extreme",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "motorola-razr-50d": {
  "chip": "MediaTek Dimensity 7300X",
  "gbSingle": 1001,
  "gbMulti": 2918,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-razr-50-ultra": {
  "chip": "Snapdragon 8s Gen 3",
  "gbSingle": 1923,
  "gbMulti": 5179,
  "modem": "Snapdragon X70 5G",
  "fiveG": true,
  "downGbps": 6.5
 },
 "motorola-razr-50": {
  "chip": "MediaTek Dimensity 7300X",
  "gbSingle": 1001,
  "gbMulti": 2918,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-razr-50s": {
  "chip": "MediaTek Dimensity 7300X",
  "gbSingle": 1001,
  "gbMulti": 2918,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.27
 },
 "motorola-edge-50-pro": {
  "chip": "Snapdragon 7 Gen 3",
  "gbSingle": 1131,
  "gbMulti": 3111,
  "modem": "Snapdragon X63 5G",
  "fiveG": true,
  "downGbps": 5
 },
 "motorola-edge-50s-pro": {
  "chip": "Snapdragon 7 Gen 3",
  "gbSingle": 1131,
  "gbMulti": 3111,
  "modem": "Snapdragon X63 5G",
  "fiveG": true,
  "downGbps": 5
 },
 "moto-g64y-5g": {
  "chip": "MediaTek Dimensity 7025",
  "gbSingle": 969,
  "gbMulti": 2321,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "moto-g64-5g": {
  "chip": "MediaTek Dimensity 7025",
  "gbSingle": 969,
  "gbMulti": 2321,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "motorola-edge-40-neo": {
  "chip": "MediaTek Dimensity 7030",
  "gbSingle": 1043,
  "gbMulti": 2472,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "moto-g24": {
  "chip": "MediaTek Helio G85",
  "gbSingle": 419,
  "gbMulti": 1461,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "motorola-razr-40s": {
  "chip": "Snapdragon 7 Gen 1",
  "gbSingle": 1044,
  "gbMulti": 2785,
  "modem": "Snapdragon X62 5G",
  "fiveG": true,
  "downGbps": 4.4
 },
 "motorola-razr-40": {
  "chip": "Snapdragon 7 Gen 1",
  "gbSingle": 1044,
  "gbMulti": 2785,
  "modem": "Snapdragon X62 5G",
  "fiveG": true,
  "downGbps": 4.4
 },
 "moto-g52j-5g-special": {
  "chip": "Snapdragon 695",
  "gbSingle": 905,
  "gbMulti": 2101,
  "modem": "Snapdragon X51 5G",
  "fiveG": true,
  "downGbps": 2.5
 },
 "motorola-razr-40-ultra": {
  "chip": "Snapdragon 8+ Gen 1",
  "gbSingle": 1761,
  "gbMulti": 4688,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "motorola-edge-40": {
  "chip": "MediaTek Dimensity 8020",
  "gbSingle": 1120,
  "gbMulti": 3665,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 4.7
 },
 "moto-g52j-ii": {
  "chip": "Snapdragon 695",
  "gbSingle": 905,
  "gbMulti": 2101,
  "modem": "Snapdragon X51 5G",
  "fiveG": true,
  "downGbps": 2.5
 },
 "moto-g53y-5g": {
  "chip": "Snapdragon 480+",
  "gbSingle": 746,
  "gbMulti": 1816,
  "modem": "Snapdragon X51 5G",
  "fiveG": true,
  "downGbps": 2.5
 },
 "moto-g53j": {
  "chip": "Snapdragon 480+",
  "gbSingle": 746,
  "gbMulti": 1816,
  "modem": "Snapdragon X51 5G",
  "fiveG": true,
  "downGbps": 2.5
 },
 "moto-g13": {
  "chip": "MediaTek Helio G85",
  "gbSingle": 419,
  "gbMulti": 1461,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g32": {
  "chip": "Snapdragon 680",
  "gbSingle": 412,
  "gbMulti": 1423,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-e32s": {
  "chip": "MediaTek Helio G37",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "motorola-edge-30-pro": {
  "chip": "Snapdragon 8 Gen 1",
  "gbSingle": 1662,
  "gbMulti": 4188,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "moto-g52j-5g": {
  "chip": "Snapdragon 695",
  "gbSingle": 905,
  "gbMulti": 2101,
  "modem": "Snapdragon X51 5G",
  "fiveG": true,
  "downGbps": 2.5
 },
 "moto-g31": {
  "chip": "MediaTek Helio G85",
  "gbSingle": 419,
  "gbMulti": 1461,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "motorola-edge20": {
  "chip": "Snapdragon 778G",
  "gbSingle": 1017,
  "gbMulti": 2943,
  "modem": "Snapdragon X53 5G",
  "fiveG": true,
  "downGbps": 3.7
 },
 "motorola-edge20-fusion": {
  "chip": "MediaTek Dimensity 800U",
  "gbSingle": 752,
  "gbMulti": 1836,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.34
 },
 "moto-g50-5g": {
  "chip": "MediaTek Dimensity 700",
  "gbSingle": 690,
  "gbMulti": 1736,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "moto-g100": {
  "chip": "Snapdragon 870",
  "gbSingle": 1298,
  "gbMulti": 3520,
  "modem": "Snapdragon X55 5G",
  "fiveG": true,
  "downGbps": 7.5
 },
 "razr-5g": {
  "chip": "Snapdragon 765G",
  "gbSingle": 799,
  "gbMulti": 1836,
  "modem": "Snapdragon X52 5G",
  "fiveG": true,
  "downGbps": 3.7
 },
 "moto-g10": {
  "chip": "Snapdragon 460",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g30": {
  "chip": "Snapdragon 662",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-e7": {
  "chip": "MediaTek Helio G25",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-e7-power": {
  "chip": "MediaTek Helio G25",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g9-play": {
  "chip": "Snapdragon 662",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g-pro": {
  "chip": "Snapdragon 665",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g8-power-lite": {
  "chip": "MediaTek Helio P35",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-e6s": {
  "chip": "MediaTek Helio G25",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g8": {
  "chip": "Snapdragon 665",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g8-power": {
  "chip": "Snapdragon 665",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g8-plus": {
  "chip": "Snapdragon 665",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g7": {
  "chip": "Snapdragon 632",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g7-plus": {
  "chip": "Snapdragon 636",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-g7-power": {
  "chip": "Snapdragon 632",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "moto-z3-play": {
  "chip": "Snapdragon 636",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 }
};
