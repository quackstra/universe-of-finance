#!/usr/bin/env python3
"""Opacity Risk Index v0.1: where unseen economic activity meets exposed people.

score    = sqrt(opacity x vulnerability), each 0-100
peer gap = score minus what a country's income level predicts

    python3 tools/opacity_risk.py          rebuild data/opacity_risk.json
    python3 tools/opacity_risk.py --check  fail if the output or dashboard is stale
    python3 tools/opacity_risk.py --fetch  refresh the inputs (needs openpyxl)
"""

import argparse
import io
import json
import math
import random
import statistics
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / "data" / "opacity_risk_inputs.json"
OUTPUT = ROOT / "data" / "opacity_risk.json"

API = "https://api.worldbank.org/v2/country/all/indicator/{}?format=json&per_page=20000&date=2014:2025"
INFORMAL_XLSX = (
    "https://thedocs.worldbank.org/en/doc/37511318c092e6fd4ca3c60f0af0bea3-0350012021"
    "/related/informal-economy-database.xlsx"
)
INDICATORS = {
    "gdp_usd": "NY.GDP.MKTP.CD",
    "gdp_per_person_ppp": "NY.GDP.PCAP.PP.CD",
    "population": "SP.POP.TOTL",
    "statistics_score": "IQ.SPI.OVRL",
    "account_pct": "FX.OWN.TOTL.ZS",
    "vulnerable_jobs_pct": "SL.EMP.VULN.ZS",
    "health_out_of_pocket_pct": "SH.XPD.OOPC.CH.ZS",
    "tax_pct_gdp": "GC.TAX.TOTL.GD.ZS",
}
GROUPS = {
    "women": "FE", "men": "MA", "poorest_40": "40", "richest_60": "60",
    "age_15_24": "YG", "age_25_plus": "OL", "primary_or_less": "PL", "secondary_plus": "SO",
}
AGGREGATES = {"WLD": "World", "SSF": "Sub-Saharan Africa", "SAS": "South Asia"}
OPACITY = ("informal_pct", "statistics_gap")
VULNERABILITY = ("no_account_pct", "vulnerable_jobs_pct", "health_out_of_pocket_pct")
PARTS = OPACITY + VULNERABILITY
DRAWS = 1000
OLDEST_CURRENT_YEAR = 2020  # inputs from before this are flagged


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(request, timeout=60).read()


def fetch() -> None:
    import openpyxl

    def latest(indicator):
        found = {}
        for row in json.loads(get(API.format(indicator)))[1]:
            code, value = row["countryiso3code"], row["value"]
            if code and value is not None and row["date"] > found.get(code, ("",))[0]:
                found[code] = (row["date"], value)
        return found

    def informal(book, name):
        rows = list(book[name].iter_rows(values_only=True))
        header = [str(h) for h in rows[0]]
        code = header.index("Code")
        years = [(int(float(h)), i) for i, h in enumerate(header)
                 if h.replace(".0", "").isdigit()]
        out = {}
        for row in rows[1:]:
            values = [(y, row[i]) for y, i in years if isinstance(row[i], (int, float))]
            if row[code] and values:
                out[row[code]] = max(values)
        return out

    names = {
        c["id"]: c["name"]
        for c in json.loads(get("https://api.worldbank.org/v2/country?format=json&per_page=400"))[1]
        if c["region"]["value"] != "Aggregates"
    }
    columns = {key: latest(code) for key, code in INDICATORS.items()}
    book = openpyxl.load_workbook(io.BytesIO(get(INFORMAL_XLSX)), read_only=True)
    columns["informal_pct"] = informal(book, "DGE_p")
    columns["informal_pct_alt"] = informal(book, "MIMIC_p")
    countries = {
        code: {"name": name, **{
            key: {"value": round(col[code][1], 3), "year": int(col[code][0])}
            for key, col in columns.items() if code in col
        }}
        for code, name in sorted(names.items())
    }
    accounts = {g: latest(f"FX.OWN.TOTL.{s}.ZS") for g, s in GROUPS.items()}
    INPUTS.write_text(json.dumps({
        "sources": {
            "informal_pct": f"World Bank Informal Economy Database, DGE model: {INFORMAL_XLSX}",
            "informal_pct_alt": "Same database, MIMIC model",
            **{k: f"World Bank indicator {v}: https://data.worldbank.org/indicator/{v}"
               for k, v in INDICATORS.items()},
        },
        "account_pct_by_group": {
            AGGREGATES[a]: {g: {"value": round(accounts[g][a][1], 2), "year": int(accounts[g][a][0])}
                            for g in GROUPS}
            for a in AGGREGATES
        },
        "countries": countries,
    }, indent=1, ensure_ascii=False) + "\n")


def scale(values: dict) -> dict:
    """0-1 between the 3rd and 97th percentile, so outliers can't set the scale."""
    ordered = sorted(values.values())
    low = ordered[int(0.03 * len(ordered))]
    high = ordered[int(0.97 * len(ordered)) - 1]
    return {k: min(1.0, max(0.0, (v - low) / (high - low))) for k, v in values.items()}


def ranks(values: dict) -> dict:
    return {k: i for i, k in enumerate(sorted(values, key=lambda k: -values[k]), 1)}


def rank_correlation(a: dict, b: dict) -> float:
    ra, rb, n = ranks(a), ranks(b), len(a)
    return 1 - 6 * sum((ra[k] - rb[k]) ** 2 for k in ra) / (n * (n * n - 1))


def score(parts: dict, weights: dict) -> dict:
    def mean(code, keys):
        return sum(weights[k] * parts[k][code] for k in keys) / sum(weights[k] for k in keys)

    return {
        c: 100 * math.sqrt(max(mean(c, OPACITY), 0.01) * max(mean(c, VULNERABILITY), 0.01))
        for c in parts[PARTS[0]]
    }


def income_gap(scores: dict, income: dict) -> dict:
    logs = {c: math.log(income[c]) for c in scores}
    mx, my = statistics.mean(logs.values()), statistics.mean(scores.values())
    slope = (sum((logs[c] - mx) * (scores[c] - my) for c in scores)
             / sum((x - mx) ** 2 for x in logs.values()))
    return {c: scores[c] - my - slope * (logs[c] - mx) for c in scores}


def build() -> dict:
    data = json.loads(INPUTS.read_text())
    countries = data["countries"]

    def value(code, key):
        return countries[code].get(key, {}).get("value")

    needed = ("gdp_usd", "gdp_per_person_ppp", "population", "informal_pct",
              "statistics_score", "account_pct", *VULNERABILITY[1:])
    scored = [c for c in countries if all(value(c, k) is not None for k in needed)]
    raw = {
        "informal_pct": {c: value(c, "informal_pct") for c in scored},
        "statistics_gap": {c: 100 - value(c, "statistics_score") for c in scored},
        "no_account_pct": {c: 100 - value(c, "account_pct") for c in scored},
        "vulnerable_jobs_pct": {c: value(c, "vulnerable_jobs_pct") for c in scored},
        "health_out_of_pocket_pct": {c: value(c, "health_out_of_pocket_pct") for c in scored},
    }
    parts = {k: scale(v) for k, v in raw.items()}
    alt = scale({c: value(c, "informal_pct_alt") or value(c, "informal_pct") for c in scored})
    income = {c: value(c, "gdp_per_person_ppp") for c in scored}
    population = {c: value(c, "population") for c in scored}

    main = score(parts, dict.fromkeys(PARTS, 1))
    gap = income_gap(main, income)
    rng = random.Random(1)
    gap_draws, rank_draws = {c: [] for c in scored}, {c: [] for c in scored}
    for _ in range(DRAWS):
        drawn = parts if rng.random() < 0.5 else {**parts, "informal_pct": alt}
        s = score(drawn, {k: rng.uniform(0.5, 1.5) for k in PARTS})
        g, r = income_gap(s, income), ranks(s)
        for c in scored:
            gap_draws[c].append(g[c])
            rank_draws[c].append(r[c])

    def span(values):
        values = sorted(values)
        return values[int(0.05 * DRAWS)], values[int(0.95 * DRAWS) - 1]

    weighted = {c: main[c] * population[c] for c in scored}
    rank = ranks(main)
    rows = []
    for c in sorted(scored, key=lambda c: rank[c]):
        hidden = value(c, "informal_pct") / 100 * value(c, "gdp_usd")
        tax = value(c, "tax_pct_gdp")
        gap_low, gap_high = span(gap_draws[c])
        old = [k for k in needed if countries[c][k]["year"] < OLDEST_CURRENT_YEAR]
        rows.append({
            "code": c, "name": countries[c]["name"], "population": round(population[c]),
            "old_inputs": [f"{k} ({countries[c][k]['year']})" for k in old],
            "score": round(main[c], 1), "rank": rank[c], "rank_range": list(span(rank_draws[c])),
            "peer_gap": round(gap[c], 1), "peer_gap_range": [round(gap_low, 1), round(gap_high, 1)],
            "share_of_people_weighted_risk_pct": round(100 * weighted[c] / sum(weighted.values()), 2),
            "hidden_output_usd_bn": round(hidden / 1e9, 1),
            "lost_tax_ceiling_usd_bn": None if tax is None else round(hidden * tax / 1e11, 2),
        })

    def informal_total(key):
        have = [c for c in countries if value(c, key) is not None and value(c, "gdp_usd")]
        gdp = sum(value(c, "gdp_usd") for c in have)
        hidden = sum(value(c, key) / 100 * value(c, "gdp_usd") for c in have)
        return {"countries": len(have), "usd_tn": round(hidden / 1e12, 1),
                "pct_gdp": round(100 * hidden / gdp, 1)}

    taxed = [c for c in countries if all(
        value(c, k) is not None for k in ("informal_pct", "gdp_usd", "tax_pct_gdp"))]
    ceiling = sum(value(c, "informal_pct") * value(c, "gdp_usd") * value(c, "tax_pct_gdp")
                  for c in taxed) / 1e4
    world_population = sum(value(c, "population") or 0 for c in countries)
    return {
        "version": "0.1",
        "generated_by": "tools/opacity_risk.py",
        "status": "Experimental. Scores rank exposure to unseen activity. They do not measure damage.",
        "coverage": {
            "countries": len(scored),
            "population_pct": round(100 * sum(population.values()) / world_population, 1),
            "largest_unscored": [countries[c]["name"] for c in sorted(
                (c for c in countries if c not in main and value(c, "population")),
                key=lambda c: -value(c, "population"))[:8]],
        },
        "hidden_output": {
            "world_bank_dge": informal_total("informal_pct"),
            "world_bank_mimic": informal_total("informal_pct_alt"),
            "ey_2023_pct_gdp": 11.8,
        },
        "lost_tax": {
            "domestic_ceiling_usd_tn": round(ceiling / 1e12, 2),
            "domestic_countries": len(taxed),
            "domestic_basis": "Hidden output times each country's tax-to-GDP ratio. An upper bound: much of this activity legally owes little or nothing.",
            "cross_border_usd_bn": 492,
            "cross_border_source": "Tax Justice Network, State of Tax Justice 2024 (separate licence, not CC BY)",
        },
        "tests": {
            "rank_correlation_with_low_income": round(
                rank_correlation(main, {c: -income[c] for c in scored}), 2),
            "peer_gap_correlation_with_low_income": round(
                rank_correlation(gap, {c: -income[c] for c in scored}), 2),
            "draws": DRAWS,
            "peer_gap_sign_holds_in_90pct_of_draws": sum(
                1 for r in rows if r["peer_gap_range"][0] > 0 or r["peer_gap_range"][1] < 0),
        },
        "no_account_pct_by_group": {
            place: {g: round(100 - v["value"], 1) for g, v in groups.items()}
            for place, groups in data["account_pct_by_group"].items()
        },
        "countries": rows,
    }


def render(result: dict) -> str:
    return json.dumps(result, indent=1, ensure_ascii=False) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch:
        fetch()
    result = render(build())
    if args.check:
        fresh = OUTPUT.exists() and OUTPUT.read_text() == result
        print("PASS opacity risk output matches its inputs" if fresh
              else "opacity_risk.json is stale: run tools/opacity_risk.py")
        sys.exit(not fresh)
    OUTPUT.write_text(result)
    print(json.dumps({k: v for k, v in json.loads(result).items() if k != "countries"}, indent=1))


if __name__ == "__main__":
    main()
