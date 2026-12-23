#!/usr/bin/env python3
"""Universe-of number gates: checks that published numbers are consistent.

Shared template (source: quackstra/git-universe, templates/number-gates).
Everything project-specific lives in gates.json, so this file stays identical
across universes. Stdlib only. Exits 1 if any gate fails.

Gates
  clock     every rate equals its annual total / seconds per year
  units     every annual total declares what it counts; exceptions are listed
  subsets   anything declared a full subset adds zero to the headline
  evidence  reviewed inputs carry a quote, a deep link and a check date, and
            the number of them never drops below the ratchet
  headline  every page that quotes the headline matches the computed value,
            and no retired value survives
"""

import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent


def dig(data, path: str):
    for key in path.split("."):
        if not isinstance(data, dict) or key not in data:
            return None
        data = data[key]
    return data


def load_capsules(cfg: dict) -> dict[str, dict]:
    capsules = {}
    for path in sorted(ROOT.glob(cfg["capsules"])):
        data = json.loads(path.read_text())
        if cfg["id_key"] in data:
            capsules[data[cfg["id_key"]]] = data
    return capsules


def gate_clock(cfg, capsules, computed):
    for name, data in capsules.items():
        rate, total = dig(data, cfg["rate"]), dig(data, cfg["total"])
        if not rate or not total:
            continue
        expected = total / cfg["seconds_per_year"]
        if abs(rate / expected - 1) > cfg["tolerance"]:
            yield f"{name}: rate {rate:,.6g} but total implies {expected:,.6g}"


def gate_units(cfg, capsules, computed):
    for name, data in capsules.items():
        unit = dig(data, cfg["path"])
        expected = cfg["exceptions"].get(name, cfg["expected"])
        if unit != expected:
            yield f"{name}: unit is {unit!r}, expected {expected!r}"


def gate_subsets(cfg, capsules, computed):
    contributions = {row["slug"]: row["mid"] for row in dig(computed, cfg["rows"])}
    for name, data in capsules.items():
        if dig(data, cfg["path"]) == cfg["value"] and contributions.get(name):
            yield f"{name}: declared {cfg['value']} but adds {contributions[name]:,.1f}"


def gate_evidence(cfg, capsules, computed):
    count = 0
    for name, data in capsules.items():
        evidence = dig(data, cfg["path"])
        if evidence is None:
            if name in cfg["required"]:
                yield f"{name}: evidence is required"
            continue
        count += 1
        if not evidence.get("quote") or not evidence.get("checked"):
            yield f"{name}: evidence needs a quote and a checked date"
        if urlparse(evidence.get("url", "")).path in ("", "/"):
            yield f"{name}: evidence url must link to the document, not a homepage"
    if count < cfg["minimum"]:
        yield f"{count} capsules have evidence, ratchet is {cfg['minimum']}"


def gate_headline(cfg, capsules, computed):
    for item in cfg["values"]:
        value, quoted = dig(computed, item["computed"]), item["quoted"]
        if abs(value - quoted) > item["round_to"] / 2:
            yield f"computed {value:,.0f} no longer rounds to the quoted {quoted:,}"
        for page in item["pages"]:
            text = (ROOT / page).read_text()
            if f"{quoted:,}" not in text and str(quoted) not in text:
                yield f"{page}: does not quote {quoted:,}"
    for page in {p for item in cfg["values"] for p in item["pages"]}:
        for number, line in enumerate((ROOT / page).read_text().splitlines(), 1):
            if cfg["history_marker"] in line:
                continue
            for old in cfg["retired"]:
                if old in line:
                    yield f"{page}:{number}: still quotes retired value {old}"


GATES = {
    "clock": gate_clock,
    "units": gate_units,
    "subsets": gate_subsets,
    "evidence": gate_evidence,
    "headline": gate_headline,
}


def main() -> int:
    cfg = json.loads((ROOT / "gates.json").read_text())
    capsules = load_capsules(cfg)
    if not capsules:
        print("FAIL  no capsules found")
        return 1
    result = subprocess.run(cfg["compute"], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        print(f"FAIL  compute\n{result.stderr}")
        return 1
    computed = json.loads(result.stdout)
    failed = False
    for name, settings in cfg["gates"].items():
        errors = list(GATES[name](settings, capsules, computed))
        failed |= bool(errors)
        print(f"{'FAIL' if errors else 'PASS'}  {name}")
        for error in errors:
            print(f"      {error}")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
