# California · Avocado market

Compare California avocado arrivals, shipments and prices by size and grade. Reported subtotals can overlap with origin-level observations.

**Fresh produce** · Python 3.11 · [Portfolio index](https://github.com/pedronipalhares/br-slaughter-ibge-extractor/tree/portfolio)

> **Download verified** · The live run produced 4 local file(s) and passed the runner’s output checks. This confirms retrieval at test time. It does not establish that every historical period is complete.

## Data and method

**Source** — `docs.google.com`

1. [ca_avocado_market](extractors/ca_avocado_market.py) → `CA_AVOCADO_CROP_ANNUAL.csv`, `CA_AVOCADO_CROP_ANNUAL_STATUS.csv`, `CA_AVOCADO_GROWER_PRICES_WEEKLY.csv` and additional files.

**Implementation guide** — [`parse_volume()`](extractors/ca_avocado_market.py#L12) · [`parse_prices()`](extractors/ca_avocado_market.py#L23) · [`parse_history()`](extractors/ca_avocado_market.py#L43) · [`run()`](extractors/ca_avocado_market.py#L64)

## Installation

Use an isolated environment. The commands below use macOS or Linux.

```sh
git clone https://github.com/pedronipalhares/ca-avocado-market-extractor.git
cd ca-avocado-market-extractor
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Access and configuration

The code does not require an API key. Access remains subject to the source provider’s terms and availability.

The commission sometimes publishes a weekly sheet with no quotes. In that case, the runner skips the new price file and preserves the volume and crop-history outputs.

## Run and verify

```sh
python -m unittest -v
python run.py --check
python run.py
```

The tests load the source modules with outbound connections disabled and check local file writes, empty results, path containment and log redaction. The second command prints the [execution plan](source.json) without downloading data. The final command runs the pipeline.

## Outputs

Look under `datasets/`. The runner checks for populated files and reports how many were written during this run. A prior file can remain available when the source has no update. Check observation dates before using it.

| File or pattern | Fields and units |
| --- | --- |
| `CA_AVOCADO_CROP_ANNUAL.csv` | `DATE`, `CROP_YEAR`, `BEARING_ACRES`, `VOLUME_MILLION_LB`, `CROP_VALUE_USD`, `PRICE_CENTS_LB`, `SOURCE`, `RETRIEVED_AT` |
| `CA_AVOCADO_CROP_ANNUAL_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |
| `CA_AVOCADO_GROWER_PRICES_WEEKLY.csv` | `DATE`, `SIZE`, `GRADE`, `LOW_USD_LB`, `HIGH_USD_LB`, `UNIT`, `SOURCE`, `RETRIEVED_AT` |
| `CA_AVOCADO_GROWER_PRICES_WEEKLY_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |
| `US_AVOCADO_ORIGIN_VOLUME_WEEKLY.csv` | `DATE`, `ORIGIN`, `PARENT_ORIGIN`, `ROW_TYPE`, `METRIC`, `VALUE`, `UNIT`, `SOURCE`, `RETRIEVED_AT` |
| `US_AVOCADO_ORIGIN_VOLUME_WEEKLY_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |

## Inspect a result

Run this from the repository root after a successful refresh.

```python
from pathlib import Path

import pandas as pd

files = sorted(Path("datasets").glob("CA_AVOCADO_CROP_ANNUAL.csv"))
if not files:
    raise FileNotFoundError("Check the download summary and available products.")
frame = pd.read_csv(files[0], low_memory=False)
print(files[0].name, frame.shape)
print(frame.columns.tolist())
print(frame.tail(5).to_string(index=False))
```

## Troubleshooting and reproducibility

- **Access error** — Check the provider’s availability and your access rights. For HTTP 429, wait before retrying. Keep certificate verification enabled.
- **Empty or changed output** — Compare the source release with the expected fields above. Review the parser before filling gaps or treating missing values as zero.
- **Revision history** — Archive dated copies outside Git and record the retrieval date and source release. Re-running the same query can revise prior periods.

The repository tracks code and declared reference files. Credentials, local inputs, downloaded data, logs and virtual environments stay out of Git. Review the original provider’s terms before sharing derived data.
