# Large-Scale Spatiotemporal Analysis of Meteorological Patterns and Extreme Weather Events Across South Asia Using PySpark and Tableau

**Mausam Bhandari** — Student ID 17624561
MSc Data Science and Computational Intelligence
ST7082CEM: Big Data Management and Data Visualisation
Softwarica College of IT & E-Commerce, in collaboration with Coventry University

---

## Overview

A reproducible PySpark pipeline over 21,681,563 hourly weather observations from 715 stations
across eight South Asian countries (2001–2025), covering ingestion, profiling, quality control,
exploratory analysis, one-hour temperature forecasting and Spark performance benchmarking,
with results presented in Tableau.

Countries: Afghanistan, Bangladesh, Bhutan, India, Maldives, Nepal, Pakistan, Sri Lanka.

## Dataset

NOAA Global Historical Climatology Network-Hourly (GHCNh), by-station `GHCNh_*_por.psv` files.
Public, no registration required.

- Direct data: https://noaa-ghcnh-pds.s3.amazonaws.com/index.html
- Documentation: https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly
- DOI: https://doi.org/10.25921/jp3d-3v19

The raw archive (24.04 GB across 911 station files) is **not** included in this repository.
Download it from the link above; notebook 01 generates and verifies the download manifest.

## Live dashboards

The workbook is published on Tableau Public, so the dashboards can be explored interactively
without installing Tableau:

https://public.tableau.com/views/SouthAsiaWeatherAnalysisandTemperatureForecasting20012025/01StationNetworkandCoverage

The packaged workbook in `tableau/` contains the same 15 worksheets and 6 dashboards with the
data embedded, for anyone who prefers to open it locally.

## Environment

| Component | Version |
|---|---|
| OS | Ubuntu (Oracle VirtualBox) |
| Java | OpenJDK 17 |
| Python | 3.14.4 (project virtual environment) |
| Spark | 4.3.0 via PySpark |
| Hadoop | HDFS at `hdfs://localhost:9000` |
| Notebooks | JupyterLab |
| Visualisation | Tableau Desktop |

All analysis is PySpark. No pandas, NumPy, scikit-learn or Python plotting library is used,
and the data is never collected to the driver.

## Repository layout

```
notebooks/   00-11, in execution order, with outputs retained
scripts/     download_weather.py and check_download_progress.py, run from the
             shell before notebook 01 to acquire and verify the raw archive
docs/        download manifests, station lists, review logs, requirements.txt,
             the Spark physical plans and query-plan export, and the planning
             notes used during the project
tableau/     packaged Tableau workbook (15 worksheets, 6 dashboards) and the
             26 CSV datasets it reads, exported by notebook 10
```

NOAA's PDF documentation is not redistributed here; the plain-text equivalents it ships
with (`docs/ghcnh_DOCUMENTATION.txt` and `docs/ghcnh-columns.txt`) are included, and the PDFs
are available from the documentation link above.

Screen captures of installation, execution and results are not kept in this repository. They
are reproduced in the submitted report, in Appendix A and Appendix C.

## Running the pipeline

1. Create the HDFS tree under `/user/<you>/ST7082CEM_Weather_Project` with sub-directories
   `raw`, `cleaned`, `features`, `results`, `models`, `benchmarks`, `development`.
2. Run `scripts/download_weather.py` to fetch the station files against
   `docs/download_manifest_updated.csv`. It verifies each file by size, retries up to three
   times, writes to a `.part` file before renaming, and skips anything already complete, so
   it can be stopped and resumed. `scripts/check_download_progress.py` reports progress.
   Place the files unaltered under `raw`.
3. Run notebooks `00` to `10` in numerical order. Notebook `11` is optional and changes
   nothing: it re-reads the cleaned archive, runs two representative jobs to capture Spark
   execution DAGs, and writes `docs/spark_dag_plans.txt`.

Every checkpoint is written with `mode("errorifexists")`, so a re-run halts rather than
silently overwriting an existing result. Delete the target path first if a stage must be
repeated.

Spark settings differ by stage and are set in the first cell of each notebook: `local[1]`
with 32 shuffle partitions for full-archive profiling and cleaning, `local[2]` with 64 for
feature engineering, modelling and benchmarking, 2 GB driver memory throughout, and the
session timezone fixed to UTC.

## Execution DAGs

Notebook `11` runs with adaptive query execution disabled, so the graph Spark builds matches
the code rather than its runtime rewrite. `docs/spark_dag_plans.txt` holds the physical plans
for both jobs and `docs/spark_sql_query_plan.svg` is Spark's own export of the query plan. The
scan nodes record partition pruning, predicate pushdown and a read schema of two columns out
of 341 — the columnar access behaviour behind the Parquet result below.

## Reproducibility

- Random forest and gradient-boosted trees use `seed=42`.
- The training sample and all benchmark volumes are selected with
  `pmod(xxhash64(station_id, timestamp_epoch), n)`, so the same rows are drawn every run.
- Splits are chronological by year; imputation medians are computed on training data only.
- Each notebook asserts its own row counts, column counts and timestamp ranges, so a
  deviation halts execution where it occurs.

## Results summary

| Model | Validation RMSE | Test MAE | Test RMSE | Test R² |
|---|---|---|---|---|
| Linear Regression | 1.064 | 0.791 | 1.091 | 0.974 |
| Gradient-Boosted Tree | 1.151 | 0.883 | 1.191 | 0.968 |
| Random Forest | 1.238 | 0.917 | 1.274 | 0.964 |
| Persistence (baseline) | 1.383 | 0.955 | 1.384 | 0.957 |

Linear regression reduced one-hour forecast RMSE by 21.19% against the persistence baseline
on 1,658,763 held-out test observations. At full volume, Parquet used 75.17% less storage
than pipe-separated text.

## Licence and attribution

Coursework submission. Weather data © NOAA National Centers for Environmental Information.
