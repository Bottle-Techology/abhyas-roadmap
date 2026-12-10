#!/usr/bin/env python3
"""Fetch public EMIS (CEHRD) education data for the reach map.

Reads:
  data/emis-schools.csv          reached schools by EMIS code (key, emis_code, name)
  data/emis-municipalities.csv   signed and pipeline municipalities (EMIS id, map id, stage)
Writes:
  emis-data.js                   window.EMIS_DATA, read by the Abhyas Reach section of index.html

Uses only the public, read-only endpoints behind https://emis.cehrd.gov.np (no login,
no personal data). Requests are made one at a time with a short pause.

Usage: python3 scripts/fetch_emis.py [--year 2083]
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "emis-data.js")
API = "https://emis.cehrd.gov.np/v1/api/iemisPortal"
PAUSE = 0.5
GRADES = ["ECD", "ECD/PPC", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]


def get(path, **params):
    url = f"{API}/{path}" + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "abhyas-dashboard"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                body = json.loads(r.read().decode("utf-8"))
            time.sleep(PAUSE)
            return body.get("data", body)
        except Exception as e:  # network hiccup: retry twice
            if attempt == 2:
                raise RuntimeError(f"EMIS request failed: {path} {params}: {e}")
            time.sleep(3)


def read_csv(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def school(org_id, year):
    d = get("getIEMISSchoolReportCardDashboard", organizationId=org_id, year=year)
    by = {c["class"]: c["boysCount"] + c["girlsCount"] for c in d.get("studentClassStatistics") or []}
    return {
        "name": (d.get("schoolInformation") or {}).get("organizationName"),
        "g8": by.get("8", 0), "g9": by.get("9", 0), "g10": by.get("10", 0),
        "students": (d.get("studentStatistics") or {}).get("totalStudent", 0),
        "teachers": (d.get("staffStatistics") or {}).get("totalTeacher", 0),
    }


def municipality(mid, year):
    p = get("getIEMISPalikaReport", municipalityId=mid, year=year)
    t = get("getIEMISPalikaTeacherReport", municipalityId=mid, year=year)
    sc = p.get("studentCountByClass") or {}

    def g(cls, sector=None):
        c = sc.get(cls) or {}
        return (c.get(sector) or {}).get("total", 0) if sector else c.get("grandTotal", 0)

    with10 = (p.get("schoolCountByClass") or {}).get("10") or {}
    return {
        "emis_name": p.get("municipalityName"),
        "schools": p.get("totalSchool", 0),
        "public_schools": p.get("publicSchool", 0),
        "private_schools": p.get("privateSchool", 0),
        "religious_schools": p.get("religiousSchool", 0),
        "schools_with_g10": with10.get("total", 0),
        "public_schools_with_g10": with10.get("public", 0),
        "g8": g("8"), "g9": g("9"), "g10": g("10"),
        "g810_public": g("8", "public") + g("9", "public") + g("10", "public"),
        "students": sum(v.get("grandTotal", 0) for v in sc.values() if isinstance(v, dict)),
        "teachers": (t.get("maleTeacherCount") or 0) + (t.get("femaleTeacherCount") or 0),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2083, help="EMIS academic year (BS)")
    year = ap.parse_args().year

    schools_in = read_csv("emis-schools.csv")
    munis_in = read_csv("emis-municipalities.csv")

    print("Fetching EMIS school list (code -> id)…")
    # getAllOrganizationsForSchoolGIS was removed from EMIS (404 since Dec 2026);
    # getIEMISOrganizations gives the same "code-name" + id list
    orgs = get("getIEMISOrganizations")
    by_code = {}
    for o in orgs:
        code = (o.get("name") or "").split("-", 1)[0].strip()
        if code:
            by_code[code] = o["id"]

    warnings, schools = [], {}
    for s in schools_in:
        code = s["emis_code"].strip()
        if code not in by_code:
            warnings.append(f"EMIS code {code} ({s['key']}) not found in the EMIS school list")
            continue
        rec = school(by_code[code], year)
        if not rec["students"]:
            warnings.append(f"{s['key']} ({code}): no {year} student data in EMIS")
        schools[code] = {"key": s["key"].strip(), **rec}
        print(f"  {s['key']}: G8–10 {rec['g8'] + rec['g9'] + rec['g10']}, students {rec['students']}, teachers {rec['teachers']}")

    munis = []
    for m in munis_in:
        rec = municipality(int(m["emis_municipality_id"]), year)
        if not rec["schools"]:
            warnings.append(f"{m['name']}: no {year} data in EMIS")
        munis.append({"name": m["name"].strip(), "district": m["district"].strip(), "map_id": m["map_id"].strip(),
                      "stage": m["stage"].strip(), "note": m.get("note", "").strip(), **rec})
        print(f"  {m['name']}: {rec['schools']} schools ({rec['public_schools']} public), "
              f"G8–10 {rec['g8'] + rec['g9'] + rec['g10']}, teachers {rec['teachers']}")

    data = {
        "meta": {"source": "EMIS (CEHRD) public portal, emis.cehrd.gov.np", "year": year,
                 "fetched": dt.date.today().isoformat()},
        "schools": schools,
        "municipalities": munis,
    }
    text = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if "@" in text:
        sys.exit("Refusing to write: output contains '@'")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// Generated by scripts/fetch_emis.py. Do not edit by hand.\n")
        f.write("window.EMIS_DATA = " + text + ";\n")
    print(f"emis-data.js written: {len(schools)} schools, {len(munis)} municipalities, EMIS year {year}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
