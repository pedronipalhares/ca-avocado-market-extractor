"""California Avocado Commission published market-statistics CSV parsers."""
from __future__ import annotations
from io import StringIO
import re
import logging
import pandas as pd
from import_utils import _ensure_utils_import
from produce_sources.common import get,publish
BASE="https://docs.google.com/spreadsheets/d/e/2PACX-1vSRczaFe13LXbf1QtsQQnOZjd8A4SqD4JwKofwtgJbLj6_NKc6us6gT3luOaK_SYlI_VpUx_HQRT72o/pub?single=true&output=csv&gid="
VOLUME_URL=BASE+"1951337775"; PRICE_URL=BASE+"1060484422"; HISTORY_URL=BASE+"190694812"
def num(x): return pd.to_numeric(str(x).replace("$","").replace(",",""),errors="coerce")
def parse_volume(text):
 r=list(pd.read_csv(StringIO(text),header=None).itertuples(index=False,name=None)); date=next(x[2] for x in r if len(x)>2 and re.match(r"\d\d/\d\d/\d{4}",str(x[2]))); section=""; out=[]
 for x in r:
  label=str(x[1]).strip() if len(x)>1 else ""
  if "Detail" in label: section=label
  if label and any(pd.notna(num(c)) for c in x[2:]):
   row_type="total" if "TOTAL" in label or label in {"GRAND TOTAL","INDUSTRY ADJUSTED","IMPORT TOTAL"} else ('subset' if label in {'CA EXPORT','CA ORGANIC','IMPORTED (Greens)'} else ("origin" if "Imported" in section or section=="Other Detail" else "variety"))
   for metric,col in [("ARRIVALS_LB",2),("AMRIC_SHIPMENTS_LB",3),("ARRIVALS_YTD_LB",4),("AMRIC_SHIPMENTS_YTD_LB",5)]:
    v=num(x[col]);
    if pd.notna(v): out.append({"DATE":pd.to_datetime(date).strftime("%Y-%m-%d"),"ORIGIN":label,"PARENT_ORIGIN":section,"ROW_TYPE":row_type,"METRIC":metric,"VALUE":v,"UNIT":"LB","SOURCE":"California Avocado Commission"})
 return pd.DataFrame(out)
def parse_prices(text):
    table = pd.read_csv(StringIO(text), header=None, dtype=str)
    week = pd.to_datetime(table.iloc[2, 1], format="%m/%d/%Y").date().isoformat()
    rows = []
    for _, row in table.iloc[5:].iterrows():
        size = str(row[1]).strip()
        if not size.isdigit():
            continue
        for grade, low, high in (("CONVENTIONAL", 2, 3), ("ORGANIC", 4, 5)):
            lower, upper = num(row[low]), num(row[high])
            if pd.isna(lower) and pd.isna(upper):
                continue
            if pd.isna(lower) or pd.isna(upper) or not 0 <= lower <= upper:
                raise ValueError(f"Invalid {grade} range for size {size}")
            rows.append({"DATE": week, "SIZE": size, "GRADE": grade,
                         "LOW_USD_LB": lower, "HIGH_USD_LB": upper,
                         "UNIT": "USD_PER_LB", "SOURCE": "California Avocado Commission"})
    return pd.DataFrame(rows)


def parse_history(text):
    table = pd.read_csv(StringIO(text), header=1)
    valid = table["Year"].astype(str).str.strip().str.fullmatch(r"\d{2}/\d{2}\*?")
    table = table.loc[valid].copy()
    if table.empty:
        raise ValueError("No crop years found in California history")
    crop = table["Year"].str.strip()
    end = crop.str.extract(r"/(\d{2})")[0].astype(int)
    years = end.where(end >= 70, end + 100) + 1900
    return pd.DataFrame({
        "DATE": years.astype(str) + "-12-31",
        "CROP_YEAR": crop.str.rstrip("*"),
        "ESTIMATED": crop.str.endswith("*"),
        "BEARING_ACRES": table.iloc[:, 2].map(num),
        "VOLUME_MILLION_LB": table.iloc[:, 3].map(num),
        "CROP_VALUE_USD": table.iloc[:, 4].map(num),
        "PRICE_CENTS_LB": table.iloc[:, 5].map(num),
        "SOURCE": "California Avocado Commission",
    })


def run():
 volume=publish(parse_volume(get(VOLUME_URL).text),"US_AVOCADO_ORIGIN_VOLUME_WEEKLY",keys=["DATE","ORIGIN","PARENT_ORIGIN","METRIC"],numeric=["VALUE"],source="California Avocado Commission",note="Weekly arrivals and AMRIC shipments, including separately labelled season-to-date metrics. Totals, varieties, physical origins and subsets overlap and must not be summed together.")
 price_text=get(PRICE_URL).text
 quoted=parse_prices(price_text)
 if quoted.empty and "no quote" in price_text.lower():
  logging.warning("No grower quotations this week. Skipping price output.")
  prices=None
 else:
  prices=publish(quoted,"CA_AVOCADO_GROWER_PRICES_WEEKLY",keys=["DATE","SIZE","GRADE"],numeric=["LOW_USD_LB","HIGH_USD_LB"],source="California Avocado Commission",note="Reported conventional and organic weekly price ranges.")
 history=parse_history(get(HISTORY_URL).text)
 future = pd.to_datetime(history["DATE"]) > pd.Timestamp.today()
 if (future & ~history["ESTIMATED"]).any():
  raise ValueError("Unexpected future actual crop year")
 hist=publish(history,"CA_AVOCADO_CROP_ANNUAL",keys=["DATE"],allow_future=True,numeric=["BEARING_ACRES","VOLUME_MILLION_LB","CROP_VALUE_USD","PRICE_CENTS_LB"],source="California Avocado Commission",note="Annual historical crop statistics; source crop years normalized to end year.")
 return volume,prices,hist
if __name__=="__main__": run()
