#!/usr/bin/env python3
"""De-duplicated global TPS by year, 2015-2024, using the Big Number's own rules.

The 2024 point is the Big Number. Earlier years use published counts for China
wallets, cards and real-time payments. Every other category keeps its 2024 net
value and follows the shape of its own history, so its overlap share is held at
the 2024 level.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from big_number import (
    ANALYSIS_ROOT,
    DEDUCTIONS,
    SECONDS_PER_YEAR,
    compute_deduped,
    load_all_categories,
)

SERIES_DIR = ANALYSIS_ROOT / "timeseries"
OUTPUT = SERIES_DIR / "growth_net.json"
YEARS = [str(y) for y in range(2015, 2025)]
BILLION_TPS = 1e9 / SECONDS_PER_YEAR
UNIONPAY_OVERLAP = DEDUCTIONS["digital-wallets"]["deductions"][2]["amount"] / 1e9


def shape(points: dict[str, float]) -> dict[str, float]:
    """Each year as a share of 2024. Gaps are interpolated; years before the
    first point keep its value."""
    known = sorted((int(y), v) for y, v in points.items() if int(y) <= 2024)
    out = {}
    for year in map(int, YEARS):
        before = [p for p in known if p[0] <= year]
        after = [p for p in known if p[0] >= year]
        if not before:
            value = after[0][1]
        else:
            (y0, v0), (y1, v1) = before[-1], after[0]
            value = v0 if y0 == y1 else v0 + (v1 - v0) * (year - y0) / (y1 - y0)
        out[str(year)] = value / known[-1][1]
    return out


def build(overlap_scale: float = 1.0, flat_plug: bool = False) -> dict:
    inputs = json.loads((SERIES_DIR / "growth_inputs.json").read_text())
    old = {
        c["slug"]: {y: v["value"] for y, v in c["annual_txn_count"].items()}
        for c in json.loads((SERIES_DIR / "data.json").read_text())["categories"]
    }
    capsules = load_all_categories()
    net = {
        c["slug"]: c["effective_tps"]
        for s in compute_deduped(capsules)["by_sector"].values()
        for c in s["categories"]
    }

    def observed(name):
        return {y: inputs[name]["years"][y]["value"] for y in YEARS}

    china, cards = observed("china_wallets"), observed("cards")
    unionpay_pct = {y: v["value"] for y, v in
                    inputs["unionpay_share_of_cards_pct"]["years"].items()}
    unionpay_shape = shape(unionpay_pct)
    rtp, batch = observed("real_time_payments"), inputs["batch_transfers"]
    ach_growth = (batch["ach_2024"] / batch["ach_2015"]) ** (1 / 9)

    rows = {}
    rows["china-wallets"] = {
        y: (
            china[y]
            - UNIONPAY_OVERLAP * overlap_scale * unionpay_shape[y]
            * cards[y] / cards["2024"]
        )
        * BILLION_TPS
        for y in YEARS
    }
    plug = net["digital-wallets"] - (china["2024"] - UNIONPAY_OVERLAP) * BILLION_TPS
    wallet_shape = shape(observed("other_wallets"))
    rows["other-wallets"] = {
        y: plug * (1 if flat_plug else wallet_shape[y]) for y in YEARS
    }
    rows["consumer-cards"] = {y: cards[y] * BILLION_TPS for y in YEARS}
    rows["bank-transfers"] = {
        y: (rtp[y] + batch["value_2024"] / ach_growth ** (2024 - int(y))) * BILLION_TPS
        for y in YEARS
    }
    done = {"digital-wallets", "consumer-cards", "bank-transfers"}
    no_history = []
    for cat in capsules:
        slug = cat["slug"]
        if slug in done or not net[slug]:
            continue
        points = old.get(slug) or {
            str(h["year"]): h["annual_volume"]
            for h in cat.get("historic") or []
            if h.get("annual_volume")
        }
        points = {y: v for y, v in points.items() if v is not None}
        if "2024" not in points:
            no_history.append(slug)
            points = {"2024": 1}
        ratio = shape(points)
        rows[slug] = {y: net[slug] * ratio[y] for y in YEARS}
    total = {y: sum(r[y] for r in rows.values()) for y in YEARS}
    return {"total": total, "rows": rows, "headline": sum(net.values()),
            "no_history": no_history}


def report() -> dict:
    main = build()
    total, china = main["total"], main["rows"]["china-wallets"]

    def multiple(t):
        return t["2024"] / t["2015"]

    alternatives = {
        "no UnionPay overlap": build(overlap_scale=0)["total"],
        "all UnionPay payments overlap": build(overlap_scale=2)["total"],
        "other wallets flat since 2015": build(flat_plug=True)["total"],
    }
    rest = {y: total[y] - china[y] for y in YEARS}
    return {
        "generated_by": "tools/growth_series.py",
        "unit": "transactions per second, de-duplicated, calendar average",
        "net_tps": {y: round(v) for y, v in total.items()},
        "china_wallets_net_tps": {y: round(v) for y, v in china.items()},
        "excluding_china_wallets": {y: round(v) for y, v in rest.items()},
        "multiple_2015_2024": round(multiple(total), 2),
        "multiple_excluding_china_wallets": round(multiple(rest), 2),
        "cagr_pct": round((multiple(total) ** (1 / 9) - 1) * 100, 1),
        "china_share_of_growth_pct": round(
            100 * (china["2024"] - china["2015"]) / (total["2024"] - total["2015"]), 1
        ),
        "multiple_under_other_assumptions": {
            k: round(multiple(t), 2) for k, t in alternatives.items()
        },
        "held_flat_no_history": main["no_history"],
        "by_category": {
            s: {y: round(v, 1) for y, v in r.items()} for s, r in main["rows"].items()
        },
    }


def check(result: dict) -> list[str]:
    errors = []
    headline = build()["headline"]
    if abs(result["net_tps"]["2024"] - headline) > 1:
        errors.append(f"2024 is {result['net_tps']['2024']}, Big Number is {headline:.0f}")
    if not OUTPUT.exists() or json.loads(OUTPUT.read_text()) != result:
        errors.append("growth_net.json is stale: run tools/growth_series.py")
    html = (ANALYSIS_ROOT.parent / "index.html").read_text()
    block = re.search(r"const TIME_SERIES = \{(.*?)\};", html, re.S)
    for name, key in (("values", "net_tps"), ("exChina", "excluding_china_wallets")):
        found = block and re.search(name + r":\s*\[([\d,\s]+)\]", block.group(1))
        shown = [int(v) for v in found.group(1).split(",")] if found else None
        wanted = [round(v, -2) for v in result[key].values()]
        if shown != wanted:
            errors.append(f"index.html TIME_SERIES.{name} should be {wanted}")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if outputs are stale")
    args = parser.parse_args()
    result = report()
    if args.check:
        errors = check(result)
        print("\n".join(errors) or "PASS growth series matches the Big Number and chart")
        sys.exit(bool(errors))
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "by_category"}, indent=2))


if __name__ == "__main__":
    main()
