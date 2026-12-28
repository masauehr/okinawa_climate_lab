"""沖縄の GHCN-Daily 地点について、年ごとの有効日数を調べる（標準ライブラリのみ）。

使い方:
    python3 src/check_stations.py
データは data/ に保存し、2回目以降は再利用する（data/ は git 管理外）。
"""
import calendar
import csv
import datetime
import urllib.request
from collections import defaultdict
from pathlib import Path

BASE = "https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STATIONS = {
    "JA000047936": "那覇",
    "JA000047940": "名護",
    "JA000047929": "久米島",
    "JAM00047918": "石垣島",
    "JAM00047927": "宮古島",
    "JAM00047945": "南大東",
}
# この割合以上の日がそろった年を「使える年」とする
MIN_RATIO = 0.9


def fetch(station_id):
    """地点別 CSV を取得してパスを返す（取得済みなら再利用）"""
    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / f"{station_id}.csv"
    if not path.exists():
        tmp = path.with_suffix(".part")
        urllib.request.urlretrieve(f"{BASE}{station_id}.csv", tmp)
        tmp.replace(path)
    return path


def count_days(path, element):
    """品質フラグの付いていない値がある日数を年ごとに数える"""
    days = defaultdict(int)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row["ELEMENT"] == element and not row["Q_FLAG"]:
                days[int(row["DATE"][:4])] += 1
    return days


def main():
    this_year = datetime.date.today().year
    print("地点 | 要素 | 期間 | 使える年数 | 使える年が欠ける年数")
    for station_id, name in STATIONS.items():
        path = fetch(station_id)
        for element in ("TMAX", "TMIN"):
            days = count_days(path, element)
            years = [y for y in days if y < this_year]  # 今年は途中なので除く
            first, last = min(years), max(years)
            good = sum(
                1 for y in years
                if days[y] >= MIN_RATIO * (366 if calendar.isleap(y) else 365)
            )
            print(f"{name} | {element} | {first}-{last} | {good} | {last - first + 1 - good}")


if __name__ == "__main__":
    main()
