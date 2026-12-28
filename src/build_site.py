"""気象庁の年ごとの値から公開ページ docs/index.html を作る（標準ライブラリのみ）。

使い方:
    python3 src/build_site.py
"""
import json
from pathlib import Path

from compare_jma import DATA_DIR, STATIONS, jma_annual

ROOT = Path(__file__).resolve().parent.parent
FIRST, LAST = 1966, 2025


def main():
    DATA_DIR.mkdir(exist_ok=True)
    data, flagged = [], []
    for name, block_no in STATIONS.values():
        annual = jma_annual(block_no)
        missing = [y for y in range(FIRST, LAST + 1) if y not in annual]
        if missing:
            raise SystemExit(f"{name}: 値の無い年があります {missing}")
        rows = [[y, annual[y][0], annual[y][3]] for y in range(FIRST, LAST + 1)]
        data.append({"name": name, "rows": rows})
        flagged += [f"{name} {y}年" for y in range(FIRST, LAST + 1) if annual[y][2]]

    note = ""
    if flagged:
        note = f"<li>次の年は欠測を含む値です: {'、'.join(flagged)}。</li>"
    page = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
    page = page.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    page = page.replace("__NOTE__", note)
    out = ROOT / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print("生成:", out, "/ 欠測を含む年:", flagged or "なし")
    for s in data:
        dec = [sum(r[1] for r in s["rows"][i:i + 10]) / 10 for i in range(0, 60, 10)]
        print(s["name"], [round(v, 1) for v in dec])


if __name__ == "__main__":
    main()
