"""Download indicator data from EMISS (fedstat.ru) as SDMX-ML files.

EMISS (ЕМИСС, Unified Interdepartmental Statistical Information System) is the
official Russian statistics portal. For each indicator the script opens the
indicator page, selects every year and every region shown there, and asks the
portal for the same SDMX export that the page's "Скачать -> SDMX" button gives.

Usage (from the repository root):
    python scripts/download_emiss.py           # download files that are missing
    python scripts/download_emiss.py --force   # download every file again
    python scripts/download_emiss.py 59824     # only the indicators named

Output: data/raw/emiss_<id>.xml and data/raw/emiss_download_log.csv
Only the Python standard library is needed. fedstat.ru may refuse requests
from outside Russia.
"""
import csv
import datetime as dt
import hashlib
import http.cookiejar
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

INDICATORS = {
    59824: "Employment rate of women with preschool-age children (0-6)",
    59825: "Employment rate of women with children under 3",
    59529: "Gross preschool enrolment ratio, % of children aged 1-6",
    59530: "Preschool places per 1,000 children of preschool age",
    59578: "Availability of preschool education for children aged 1.5-3",
    60905: "Availability of preschool education for children aged 2 months-3 years",
    60906: "Availability of preschool education for children aged 3-7",
}
BASE = "https://www.fedstat.ru"
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"

FILTER_RE = re.compile(
    r"(\d+):\s*\{\s*title:\s*'((?:[^'\\]|\\.)*)',\s*all:\s*(?:true|false),\s*"
    r"values:\s*\{(.*?)\}\s*,\s*indicator:", re.S)
VALUE_RE = re.compile(
    r"(\d+):\s*\{\s*title:\s*'((?:[^'\\]|\\.)*)',\s*(?:code:\s*'[^']*',\s*)?"
    r"order:\s*\d+,\s*checked:\s*(?:true|false)\s*\}", re.S)


def unescape_js(text):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), text)


def make_opener():
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    opener.addheaders = [("User-Agent", "Mozilla/5.0 (research data download)")]
    return opener


def download(opener, ind_id):
    page_url = f"{BASE}/indicator/{ind_id}"
    html = unescape_js(opener.open(page_url, timeout=60).read().decode("utf-8"))
    token = re.search(r'name="token" value="([^"]+)"', html).group(1)
    title = re.search(r"new FGrid\(\{.*?title:\s*'((?:[^'\\]|\\.)*)'", html, re.S).group(1)
    filters = {}
    for fid, ftitle, block in FILTER_RE.findall(html):
        values = VALUE_RE.findall(block)
        if ftitle == "Тип поселения":
            # The SDMX export drops this dimension, so ask for the totals only;
            # otherwise urban and rural values get mixed in one series.
            values = [v for v in values if v[1] == "Всего"]
        filters[int(fid)] = (ftitle, [v[0] for v in values])
    okato = [f for f, (t, _) in filters.items() if "ОКАТО" in t]
    if not okato or 3 not in filters:
        raise RuntimeError(f"{ind_id}: unexpected page layout {list(filters)}")
    params = [("id", str(ind_id)), ("lineObjectIds", str(okato[0])), ("columnObjectIds", "3")]
    params += [("filterObjectIds", str(f)) for f in filters if f not in (okato[0], 3)]
    for f, (_, values) in filters.items():
        params += [("selectedFilterIds", f"{f}_{v}") for v in values]
    form = [("title", title), ("struts.token.name", "token"), ("token", token)] + params
    req = urllib.request.Request(f"{BASE}/indicator/downloadData.do?format=sdmx",
                                 data=urllib.parse.urlencode(form).encode("utf-8"))
    body = opener.open(req, timeout=120).read()
    if b"GenericData" not in body[:2000]:
        raise RuntimeError(f"{ind_id}: the answer is not an SDMX file")
    years = filters[3][1]
    return title, body, years, len(filters[okato[0]][1])


def write_log(log_path, rows):
    ordered = [rows[i] for i in INDICATORS if i in rows]
    with open(log_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ordered[0]))
        w.writeheader()
        w.writerows(ordered)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    force = "--force" in sys.argv
    wanted = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(INDICATORS)
    log_path = OUT / "emiss_download_log.csv"
    rows = {}
    if log_path.exists():
        with open(log_path, encoding="utf-8") as f:
            rows = {int(r["indicator_id"]): r for r in csv.DictReader(f)}
    opener = make_opener()
    for ind_id in wanted:
        path = OUT / f"emiss_{ind_id}.xml"
        if path.exists() and ind_id in rows and not force:
            print(f"{ind_id}: kept existing {path.name} (use --force to download again)")
            continue
        for attempt in range(4):  # the portal sometimes answers 503 or drops the connection
            try:
                title, body, years, n_units = download(opener, ind_id)
                break
            except urllib.error.URLError as err:  # HTTPError is a URLError too
                code = getattr(err, "code", None)
                if (code is not None and code not in (502, 503, 504)) or attempt == 3:
                    raise
                wait = 15 * (attempt + 1)
                print(f"{ind_id}: {code or err.reason}, retrying in {wait} s")
                time.sleep(wait)
        path.write_bytes(body)
        rows[ind_id] = {
            "indicator_id": ind_id, "title_ru": title, "label_en": INDICATORS[ind_id],
            "source_url": f"{BASE}/indicator/{ind_id}", "years": f"{min(years)}-{max(years)}",
            "territorial_units": n_units, "file": path.name, "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "retrieved_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        write_log(log_path, rows)  # saved after every file, so an interrupted run keeps its work
        print(f"{ind_id}: {len(body):>8} bytes, years {min(years)}-{max(years)}, {n_units} units")
        time.sleep(3)


if __name__ == "__main__":
    main()
