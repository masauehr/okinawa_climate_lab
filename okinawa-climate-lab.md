# okinawa_climate_lab マニュアル

沖縄の気候の長期変化を、公開データと BigQuery で調べる。2026-12-28 作成。

## データの候補
| データ | 置き場所 | 特徴・注意 |
|---|---|---|
| GHCN-Daily（NOAA） | AWS の公開データ、BigQuery `bigquery-public-data.ghcn_d` | 手元でも取得できる。沖縄は欠測が多い（README の表） |
| GSOD（NOAA） | BigQuery `bigquery-public-data.noaa_gsod` | 4地点は1973〜2024年がそろう。2025年以降は不足。気温は華氏 |
| ERA5（再解析） | Cloud Storage の公開データ | 欠測はないが観測そのものではない。小さい島は表現しきれない |
| 気象庁の過去の気象データ | 気象庁ホームページ | 基準にする観測値。取得方法と利用条件の確認が必要 |

GHCN・GSOD の日の区切りは日本の日界と違う可能性があるので、気象庁の値と照合してから使う。

## 手元での確認（GHCN-Daily）
```bash
cd ~/projects/okinawa_climate_lab
python3 src/check_stations.py
```

## Cloud Shell での確認（GSOD）
```bash
gcloud config set project uehr-lab
git clone https://github.com/masauehr/okinawa_climate_lab.git
cd okinawa_climate_lab
bq query --use_legacy_sql=false --maximum_bytes_billed=20000000000 < sql/gsod_coverage.sql
```
`git clone` は GitHub にリポジトリを公開した場合の手順。非公開の場合は、SQL を BigQuery の画面に貼り付けて実行する。

## 猛暑日・熱帯夜の集計（GSOD）
```bash
cd ~/okinawa_climate_lab && git pull
bq query --use_legacy_sql=false --maximum_bytes_billed=20000000000 --max_rows=1000 --format=csv < sql/gsod_hot_days.sql
```
## 気象庁の値との照合
SQL の結果を `data/gsod_hot_days.csv` に保存して実行する。
```bash
python3 src/compare_jma.py
```
2026-12-28 の照合では、熱帯夜の日数は GSOD が平均1〜5日少なく、年によって最大24日ずれた。主データは気象庁の値にする。

## 公開ページの作り直し
公開先: <https://masauehr.github.io/okinawa_climate_lab/>（GitHub Pages・`main` の `/docs`。push すると反映される）

```bash
python3 src/build_site.py
```

- 対象は1966〜2025年の4地点（気象庁の年ごとの値）。熱帯夜と真夏日（最高30℃以上）を地点ごとの折れ線2本で載せる。沖縄は猛暑日（35℃以上）がほとんど無いため、真夏日を指標にする。
- ひな形は `web/template.html`、出力は `docs/index.html`。
- 年を延ばすときは `src/build_site.py` の `FIRST` / `LAST` と、`web/template.html` の10年区切りを直す。
- 取得済みのページは `data/` に残るので、新しい年を取り込むときは該当の HTML を消してから実行する。
