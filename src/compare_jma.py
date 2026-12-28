"""GSOD の熱帯夜・猛暑日の日数を、気象庁の年ごとの値と比べる（標準ライブラリのみ）。

入力: data/gsod_hot_days.csv（sql/gsod_hot_days.sql の結果を CSV で保存したもの）
使い方:
    python3 src/compare_jma.py
気象庁のページは data/ に保存し、2回目以降は再利用する。
"""
import csv
import html
import re
import time
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
# GSOD の stn → (地点名, 気象庁の block_no)
STATIONS = {
    "479360": ("那覇", "47936"),
    "479180": ("石垣島", "47918"),
    "479270": ("宮古島", "47927"),
    "479450": ("南大東", "47945"),
}
URL = ("https://www.data.jma.go.jp/stats/etrn/view/annually_s.php"
       "?prec_no=91&block_no={}&year=&month=&day=&view=a2")
# 年ごとの表の列番号（最低気温≧25℃、最高気温≧30℃、最高気温≧35℃の日数）
COL_TROPICAL, COL_SUMMER, COL_HOT = 15, 18, 19


def jma_annual(block_no):
    """気象庁の年ごとの値を {年: (熱帯夜, 猛暑日, 注記あり, 真夏日)} で返す"""
    path = DATA_DIR / f"jma_{block_no}_a2.html"
    if not path.exists():
        with urllib.request.urlopen(URL.format(block_no), timeout=60) as res:
            path.write_bytes(res.read())
        time.sleep(2)  # 続けて取得するときは間隔をあける
    result = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", path.read_text(encoding="utf-8"), re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) <= COL_HOT or not cells[0].isdigit():
            continue
        picked = (cells[COL_TROPICAL], cells[COL_HOT], cells[COL_SUMMER])
        digits = [re.sub(r"\D", "", v) for v in picked]
        if all(digits):
            # ")" や "]" が付く値は、欠測を含む年
            flagged = any(re.search(r"[\)\]]", v) for v in picked)
            result[int(cells[0])] = (int(digits[0]), int(digits[1]), flagged, int(digits[2]))
    return result


def main():
    gsod = {}
    with open(DATA_DIR / "gsod_hot_days.csv", newline="") as f:
        for r in csv.DictReader(f):
            gsod[(r["stn"], int(r["year"]))] = (int(r["tropical_nights"]), int(r["hot_days"]))

    for stn, (name, block_no) in STATIONS.items():
        jma = jma_annual(block_no)
        years = sorted(y for (s, y) in gsod if s == stn and y in jma)
        diff = [gsod[(stn, y)][0] - jma[y][0] for y in years]
        print(f"\n== {name}（{years[0]}-{years[-1]}・{len(years)}年）")
        print(f"熱帯夜の差(GSOD-気象庁): 平均 {sum(diff) / len(diff):+.1f}日 / 範囲 {min(diff):+d}〜{max(diff):+d}日")
        print(f"注記つきの年: {[y for y in years if jma[y][2]]}")
        print("期間      | 熱帯夜 気象庁 | 熱帯夜 GSOD | 猛暑日 気象庁(年平均) | 猛暑日 GSOD")
        for a, b in [(1973, 1984), (1985, 1994), (1995, 2004), (2005, 2014), (2015, 2024)]:
            ys = [y for y in years if a <= y <= b]
            mean = lambda v: sum(v) / len(v)
            print(f"{a}-{b} | {mean([jma[y][0] for y in ys]):6.1f} | "
                  f"{mean([gsod[(stn, y)][0] for y in ys]):6.1f} | "
                  f"{mean([jma[y][1] for y in ys]):5.2f} | {mean([gsod[(stn, y)][1] for y in ys]):5.2f}")


if __name__ == "__main__":
    main()
