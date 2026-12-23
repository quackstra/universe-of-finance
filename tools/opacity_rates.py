#!/usr/bin/env python3
"""Copy each category's rate from the Big Number engine into data/opacity.json.

`tps` is the category's own rate. `net_tps` is after overlaps, and is what the
"share of throughput scoring 60+" headline uses. `--check` fails if stale.
"""

import json
import re
import sys
from pathlib import Path

from big_number import compute_deduped, get_val, load_all_categories

ROOT = Path(__file__).resolve().parent.parent
OPACITY = ROOT / "data" / "opacity.json"


def rate(value: float) -> float:
    return round(value) if value >= 100 else round(value, 2)


def main() -> None:
    source = (ROOT / "tools" / "build_reports.py").read_text()
    table = source[source.index("SLUG_TO_NAME"):]
    names = dict(re.findall(r'"([\w-]+)": "([^"]+)"', table[: table.index("}")]))
    capsules = load_all_categories()
    net = {c["slug"]: c["effective_tps"]
           for s in compute_deduped(capsules)["by_sector"].values() for c in s["categories"]}
    before = text = OPACITY.read_text()
    for capsule in capsules:
        name = names.get(capsule["slug"])
        if name is None:
            continue
        rates = f'"tps": {rate(get_val(capsule, "avg_tps"))}, "net_tps": {rate(net[capsule["slug"]])}'
        text, found = re.subn(
            rf'(\{{"name": "{re.escape(name)}",[^{{}}]*?)"tps": [\d.]+(?:, "net_tps": [\d.]+)?',
            lambda m: m.group(1) + rates, text)
        if found != 1:
            sys.exit(f"{name}: expected one entry in opacity.json, found {found}")
    categories = json.loads(text)["categories"]
    dark = sum(c["net_tps"] for c in categories if c["opacity"] >= 60)
    share = round(100 * dark / sum(c["net_tps"] for c in categories))
    errors = [
        f"{page} should say ~{share}%"
        for page, phrase in (
            ("index.html", f"~{share}% of categorised throughput"),
            ("opacity-methodology.md", f"~{share}% of categorised transaction throughput"),
        ) if phrase not in (ROOT / page).read_text()
    ]
    if "--check" in sys.argv:
        if text != before:
            errors.append("opacity.json rates are stale: run tools/opacity_rates.py")
        print("\n".join(errors) or f"PASS opacity rates match the Big Number ({share}% scores 60+)")
        sys.exit(bool(errors))
    OPACITY.write_text(text)
    print("\n".join(errors) or f"{share}% of net throughput scores 60+")


if __name__ == "__main__":
    main()
