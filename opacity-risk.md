---
title: "Opacity Risk Index"
layout: default
nav_order: 51
permalink: /opacity-risk/
---

# Opacity Risk Index (v0.1, experimental)

> Last updated 2026-12-22. Country scores are CC BY 4.0. Tax Justice Network figures are not.

The [Opacity Index](../opacity-methodology/) scores how dark a payment system is. This index asks
who is most exposed to what can't be seen.

**It ranks exposure. It does not measure damage.** Unrecorded activity is mostly ordinary work.

## What we found

- **About 12–17% of world GDP goes unrecorded.** The World Bank's two models give 15% and 17% for
  2020. EY's [2025 report](https://www.ey.com/content/dam/ey-unified-site/ey-com/en-gl/insights/tax/documents/ey-gl-shadow-economy-report-02-2025.pdf)
  gives 11.8% for 2023, using a different method.
- **Some countries are more exposed than their income explains.** Azerbaijan, Guinea, Nigeria,
  Guatemala and Algeria stand out. Mozambique, South Africa, Malawi, Japan and Jordan do better
  than their income predicts.
- **Young people and people with little schooling are the most invisible.** Worldwide, 33% of those
  aged 15–24 have no financial account, against 19% of older adults.
- **Cross-border tax losses are concentrated.** Eight places account for more than half of the tax
  that other countries lose. See below.

## How the score works

`score = √(opacity × vulnerability)`, each on a 0–100 scale. A country needs both to score high.

| Part | Measure | Source |
|---|---|---|
| Opacity | Unrecorded output, % of GDP (2020) | [World Bank Informal Economy Database](https://www.worldbank.org/en/research/brief/informal-economy-database) |
| Opacity | Gap in official statistics (100 minus the score) | [World Bank SPI](https://data.worldbank.org/indicator/IQ.SPI.OVRL) |
| Vulnerability | Adults with no financial account | [Global Findex](https://data.worldbank.org/indicator/FX.OWN.TOTL.ZS) |
| Vulnerability | Workers in insecure jobs | [ILO via World Bank](https://data.worldbank.org/indicator/SL.EMP.VULN.ZS) |
| Vulnerability | Health costs paid out of pocket | [WHO via World Bank](https://data.worldbank.org/indicator/SH.XPD.OOPC.CH.ZS) |

Measures within each part count equally. The **peer gap** is a country's score minus what its income
per person predicts. We lead with the peer gap because the raw score mostly tracks poverty.

## How well it holds up

| Test | Result |
|---|---|
| Does the raw score just measure poverty? | Largely. Its rank correlation with low income is 0.89. |
| Does the peer gap fix that? | Mostly. The correlation falls to 0.12. |
| Do our weights decide the answer? | We drew 1,000 versions, moving weights by ±50% and swapping the informality model. For 106 of 142 countries, the peer gap stayed on the same side of zero in at least 90% of them. |

The range beside each country on the dashboard comes from those draws. It covers our choices, not
errors in the source data.

## First harm channel: lost tax

**Hiding income does cost tax.** The IRS finds that 1% of income is misreported when it is reported by
a third party and tax is withheld. With little or no reporting it is
[55%](https://www.irs.gov/pub/irs-pdf/p5869.pdf) (US, tax years 2014–2016).

**At home: at most $2.3 trillion a year.** That multiplies unrecorded output by each country's
tax-to-GDP ratio, across 130 countries. It is an upper bound and not an estimate, because much of
this activity is too small to owe tax. As a check, the bound for the US is $287 billion. The IRS
puts tax lost on low-visibility personal income at
[$179 billion](https://www.irs.gov/pub/irs-pdf/p5869.pdf) for 2022. We expect a
wider gap in poorer countries. We don't have a defensible central figure.

**Across borders: about $492 billion a year.** This is the
[Tax Justice Network's](https://taxjustice.net/reports/the-state-of-tax-justice-2024/) 2024 estimate
for profit shifting and hidden offshore wealth. It shows that the places creating opacity are often
not the ones paying for it:

| Place | Tax it loses | Tax it costs others |
|---|---:|---:|
| Cayman Islands | under $0.1B | $45.3B |
| Hong Kong | $1.0B | $45.2B |
| Ireland | $12.7B | $40.9B |
| Singapore | $2.1B | $29.1B |
| United States | $73.2B | $37.5B |
| Germany | $43.9B | $3.7B |
| India | $21.6B | under $0.1B |

*Source: Tax Justice Network, State of Tax Justice 2024. Their data carries its own licence, so we
quote these figures and do not republish the dataset.*

The two amounts should not be added. They use different methods and may overlap.

## What it can't tell you

- **Cause.** Nothing here proves that opacity causes the vulnerability it sits beside.
- **Sector risk.** Sectors have darkness scores but no harm scores yet. Remittances, payroll, buy now
  pay later, insurance and off-exchange derivatives are the first candidates.
- **Places without data.** Iraq, Afghanistan, Yemen, Uzbekistan, Venezuela, North Korea, Syria and
  Somalia are not scored. Several are probably among the most exposed.
- **Recent change.** Unrecorded output stops at 2020. Nine countries use account data from before
  2020. They are marked "old data" and left out of the peer comparison.

## Opacity is not always bad

Cash and privacy protect people from surveillance, abuse and exclusion. This index is about
institutions that can't be checked. It is not a case for tracking individuals.

## Rebuild it

```bash
python3 tools/opacity_risk.py          # rebuild from the saved inputs
python3 tools/opacity_risk.py --fetch  # refresh the inputs first
```

Inputs with years: [`opacity_risk_inputs.json`](../data/opacity_risk_inputs.json).
Results for all 142 countries: [`opacity_risk.json`](../data/opacity_risk.json).
