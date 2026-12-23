# Universe of Finance

> Measuring every financial transaction on Earth — from Visa swipes to repo trades,
> UPI taps to video game loot boxes — expressed as one number: transactions per second.

## The Big Number

### **~98,500 de-duplicated global financial TPS**

That's ~3.1 trillion transactions per year flowing through the world's financial infrastructure.
90% range: 83,000–101,000 TPS, simulated from a low, mid and high for every category.

> **Restated 22 December 2026.** v1 said 73,750 TPS and was wrong in four ways.
> [We audited our own Big Number](analysis/BIG_NUMBER_AUDIT.md) shows each error and the fix.
> Country shares, peak load and scenarios still use the v1 base.

**Coordinated global peak: ~147,000–246,000 TPS** (flash crash on a busy quarter-end).

## The MEST Number

### **~664,000 Mutual Economic State Transitions per second**

Every transaction triggers a cascade of bilateral state changes — authorization events, clearing legs, settlement instructions, custody updates, reconciliation entries, regulatory reports. A single card swipe generates ~7 MESTs. An OTC derivative trade generates ~12.

**MEST** = any change to an economically valuable holding where more than one party has a material interest in the record. The Big Number counts transactions. The MEST Number counts what the financial system *actually does*.

| Metric | Value |
|--------|-------|
| Global MEST/s | **~664,000** (range: 500K–877K) |
| MEST multiplier | **6.7×** the Big Number |
| Annual MESTs | **~20.9 trillion** |
| Highest multiplier | OTC Derivatives (12×) |
| Highest total MESTs | Digital Wallets (~266K MEST/s) |
| Crypto MEST advantage | 60-80% fewer state changes per economic event |

See [`analysis/MEST.md`](analysis/MEST.md) for the full framework.

## The TTR Number

### **~170 billion Total Tokenizable Resources**

Every property deed, patent, carbon credit, loyalty point, vehicle registration, and insurance policy is a discrete resource that *could* live on a programmable ledger — but <0.3% currently does. The TTR Number measures the total universe of things that could be tokens.

| Metric | Value |
|--------|-------|
| Total tokenizable resources | **~170 billion** |
| Total tokenizable value | **~$890 trillion** |
| Currently tokenized | **<0.3%** (~498M on-chain) |
| Largest tier by count | Digital Native (~115B items) |
| Largest tier by value | Real Assets (~$510T, mostly real estate) |
| Tokenization of TTR would add | **~28,000 TPS** to the Big Number |

See [`analysis/TTR.md`](analysis/TTR.md) for the full framework and [`analysis/TTR_VALUATION.md`](analysis/TTR_VALUATION.md) for valuations.

| Fact | Value |
|------|-------|
| Categories measured | **29** across 7 sectors |
| Confidence scores | 34–91 (median 62) |
| Time-series | 2015–2024 total (v2), 2015–2025 by category (v1) |
| Growth rate | **~5.6×** from 2015 to 2024, about 21% a year, de-duplicated ([how](analysis/timeseries/TIMESERIES.md)) |
| Opacity Risk Index | v0.1, 142 countries: who is most exposed to unrecorded activity ([method](opacity-risk.md)) |
| Data points | 29 capsules × ~12 data fields each |

## TPS Leaderboard

| # | Category | Avg TPS | Annual Txns | Sector |
|---|----------|---------|-------------|--------|
| 1 | Digital Wallets | 53,272 | 1.68T | Payments |
| 2 | Consumer Cards | 24,503 | 772.7B | Payments |
| 3 | Bank Transfers | 15,348 | 484B | Payments |
| 4 | ETD (Derivatives, contracts) | 6,511 | 205.3B | Traditional Finance |
| 5 | Bill Payments | 3,234 | 102B | Payments |
| 6 | CEX (Crypto) | 3,209 | 101.2B | Digital Assets |
| 7 | Equity Markets | 1,950 | 61.5B | Traditional Finance |
| 8 | E-Commerce | 1,823 | 57.5B | Payments |
| 9 | ATM Withdrawals | 1,538 | 48.5B | Payments |
| 10 | IoT & M2M | 1,538 | 48.5B | Emerging |

The top 3 categories (cards + wallets + bank transfers) account for **~84% of global financial TPS** after overlaps.

## Key Findings

- **Payments dominate**: 87% of global TPS is payment transactions
- **India is everywhere**: #1 in equity trades (28% of global), #1 in real-time payments (UPI), growing fast in cards (RuPay)
- **Double-counting is ~17%** of the raw total. UPI (172B txns) is the biggest single overlap
- **Gaming and e-commerce are commerce layers, not payment layers**: 82% and 95% of their transactions are already counted in cards/bank transfers
- **BNPL is a transaction multiplier**: Each purchase creates 3.6× payment events on underlying rails
- **ATM is the only declining category**: -3% CAGR, down from 63B peak — the slow death of cash
- **Recessions barely move the Big Number** (-0.3%): Trading surges offset payment declines. Pandemics actually *increase* it (+18-28%)
- **Solana vote transactions inflate L1/L2 by 2-3×**: Real meaningful blockchain TPS is ~350-480, not ~900
- **CEX wash trading is ~20.6%** (blended): Regulated regions (<8%) vs. offshore (30-45%)

## Project Structure

```
universe-of-finance/
├── analysis/                    # 29 research capsules + cross-cutting analyses
│   ├── README.md                # Master index with full leaderboard
│   ├── OVERLAP_MATRIX.md        # Cross-sector de-duplication methodology
│   ├── CONFIDENCE_SCORECARD.md  # 0-100 confidence scores for all categories
│   ├── PEAK_TPS.md              # Peak load analysis + calendar co-occurrence
│   ├── SCENARIOS.md             # Recession / pandemic / crypto winter stress tests
│   ├── DATA_FRESHNESS.md        # Source staleness tracker
│   ├── timeseries/              # 2015-2025 annual TPS for all categories
│   └── <sector>/<category>/     # Individual capsules
│       ├── REPORT.md            # Reader-facing analysis
│       ├── data.json            # Structured data (normalized schema)
│       └── workings/            # Full calculations, assumptions, source notes
├── souls/                       # Intergalactic Recruiter — 17 expert personas
│   ├── RECRUITER.md             # Dispatch matrix + framework
│   └── <persona>/SOUL.md        # Expert persona grounded in real JDs
├── tools/                       # Analysis tooling
│   ├── big_number.py            # De-duplicated global TPS calculator
│   ├── confidence_score.py      # 0-100 confidence scoring engine
│   ├── validate_schema.py       # data.json schema validator (29/29 passing)
│   ├── data_freshness.py        # Source staleness detector
│   ├── charts.py                # Visualization suite (4 chart types)
│   └── normalize_schemas.py     # data.json schema migration tool
├── scout/                       # Data source discovery
├── architect/                   # Research methodology design
├── elves/                       # Autonomous research agent protocol
├── notes/                       # Inter-session continuity
├── TAXONOMY.md                  # Full transaction category taxonomy
└── BRIEF.md                     # Mission & methodology
```

## 29 Categories Across 7 Sectors

| Sector | Categories | Combined Gross TPS |
|--------|-----------|-------------------|
| **Payments** (11) | Consumer Cards, Digital Wallets, Bank Transfers, E-Commerce, P2P, Remittances, Bill Payments, Insurance Premiums, BNPL, Payroll, ATM Withdrawals | ~67,600 |
| **Traditional Finance** (6) | ETD, Equities, Commodities, Forex, Fixed Income, OTC Derivatives | ~13,400 |
| **Digital Assets** (4) | CEX, L1/L2 Blockchain, Stablecoins, DeFi | ~4,100 |
| **Banking** (2) | Interbank RTGS, Securities Settlement | ~100 |
| **Gaming** (2) | Microtransactions, Game Sales | ~480 |
| **Government** (1) | Tax & Government Payments | ~1,000 |
| **Emerging** (3) | IoT/M2M, RWA Tokenisation, AI Agents | ~1,540 |

*Note: Gross TPS sums include overlaps. De-duplicated total is ~98,500 TPS. Sector sums here are v1.*

## Research Methodology

Each category is researched using a **triangulation-first** approach:
1. Find 2-3 independent data sources that measure the same thing differently
2. Build bottom-up AND top-down models, then reconcile
3. Document assumptions, blind spots, and confidence explicitly
4. Quantify overlaps with other categories to enable accurate de-duplication

Research is guided by **Soul Less Employees** — 17 expert personas grounded in real job descriptions from organizations like Visa, BIS, Chainalysis, DTCC, BNY Mellon, and Gartner. Each persona brings domain-specific mental models, data sources, and documented biases to check against.

See [`souls/RECRUITER.md`](souls/RECRUITER.md) for the dispatch matrix.

## Macro Scenario Stress Tests

| Scenario | Big Number Impact | Key Driver |
|----------|------------------|------------|
| **Recession** (2008-style) | **-0.3%** (~70,500) | Trading surge offsets payment decline |
| **Pandemic** (2020-style) | **+18-28%** (~83,700-90,500) | Cash-to-digital migration |
| **Crypto Winter** | **-3.0%** (~68,600) | Crypto is only ~5% of total TPS |

## Time-Series: A Decade of Growth

Global gross TPS grew **6.7×** from 2015 to 2025. Fastest growers (2020-25 CAGR):

| Category | 2020-25 CAGR | Driver |
|----------|-------------|--------|
| RWA Tokenisation | 119% | Institutional adoption (BlackRock BUIDL) |
| Stablecoins | 103% | Settlement rail emergence |
| L1/L2 Blockchain | 77% | Solana throughput + L2 rollups |
| Digital Wallets | 21% | UPI + PIX hockey sticks |
| ETD | 18% | India NSE options explosion |

## Completed Research Runs

| Run | Focus | Key Output |
|-----|-------|------------|
| 1 | Initial 24-category pass | First Big Number (~76,000 gross) |
| 2 | Overlap quantification | De-duplicated to ~70,600. Open questions for all categories. |
| 3 | Deep triangulation + tooling | China model (±20B), Solana filter, Big Number calculator |
| 4 | Confidence upgrades + regional decomposition | Scorecard (34-91), cards/transfers/equities breakdowns |
| 5 | New categories + time-series + scenarios | 29 categories, 2015-2025 series, peak TPS, stress tests |
| 6 | Methodology overhaul + measurement SLEs | METHODOLOGY.md for all 29 categories, 3 new measurement SLEs |
| 7 | MEST framework + deep dives + confidence uplift | MEST Number (~545K/s), India & China deep dives, Sunset Watch |
| 8 | GitHub Pages + USA deep dive + MEST validation | Interactive dashboard, USA capsule, multiplier validation |
| 9 | MEST Advantage + Brazil/EU deep dives + panel review | DLT compression thesis, Brazil & EU capsules, top-3 methodology review, confidence uplift (ATM/Insurance/Payroll), site polish |
| 10 | Executive Summary + Japan/UK deep dives + MEST by country | Shareable research brief, Japan & UK capsules, per-country MEST multipliers, Dashboard v2, confidence uplift (AI Agents/Microtx/Bills) |
| 11 | TTR framework + Africa deep dive + methodology paper | Total Tokenizable Resources (~170B items, ~$890T value), Africa capsule, formal methodology, data dictionary, Dashboard v3 |

## Explore the Data

- **[Full Research Index](analysis/README.md)** — All 29 categories with TPS, confidence, and links
- **[Overlap Matrix](analysis/OVERLAP_MATRIX.md)** — How we de-duplicate the Big Number
- **[Confidence Scorecard](analysis/CONFIDENCE_SCORECARD.md)** — 0-100 scores with methodology
- **[Time-Series](analysis/timeseries/TIMESERIES.md)** — 2015-2025 data for all categories
- **[Peak TPS Analysis](analysis/PEAK_TPS.md)** — When does the world's financial infrastructure max out?
- **[Scenario Analysis](analysis/SCENARIOS.md)** — What happens in a recession, pandemic, or crypto winter?
- **[MEST Framework](analysis/MEST.md)** — Mutual Economic State Transitions (~664K/s)
- **[USA Deep Dive](analysis/deep-dives/usa/REPORT.md)** — TradFi dominance + card-heavy payments
- **[India Deep Dive](analysis/deep-dives/india/REPORT.md)** — 17.4% of global TPS on 3.5% of GDP
- **[China Opacity Report](analysis/deep-dives/china/REPORT.md)** — The ±6,000 TPS blind spot
- **[Sunset Watch](analysis/SUNSET_WATCH.md)** — Declining categories (growth outpaces decline 38:1)
- **[MEST Advantage Paper](analysis/MEST_ADVANTAGE.md)** — DLT compression thesis: crypto reduces MESTs 60-80%
- **[MESTcv — Condensation Value](analysis/MESTCV.md)** — the value of condensing MEST: ~$0.6–1.9T/yr net (the toll + the trips never taken)
- **[Cost of MEST by Sector](analysis/MEST_COST_BY_SECTOR.md)** — what each MEST type costs (securities ≫ gaming, ~1000×) + the blockchain disruption-threshold chart
- **[Brazil Deep Dive](analysis/deep-dives/brazil/REPORT.md)** — Pix #2 globally, 6.3% of global TPS
- **[EU Deep Dive](analysis/deep-dives/eu/REPORT.md)** — 18.2% of global TPS, TIPS +402% YoY
- **[Japan Deep Dive](analysis/deep-dives/japan/REPORT.md)** — Cash-to-digital transition, JPX renaissance, 4.6% of global TPS
- **[UK Deep Dive](analysis/deep-dives/uk/REPORT.md)** — FX capital of the world (38.1% of global FX), 5.7% of global TPS
- **[Executive Summary](analysis/EXECUTIVE_SUMMARY.md)** — Shareable research brief with all key findings
- **[MEST by Country](analysis/MEST_BY_COUNTRY.md)** — Per-country multiplier analysis (Brazil most efficient, USA least)
- **[TTR Framework](analysis/TTR.md)** — Total Tokenizable Resources (~170B items, <0.3% tokenized)
- **[TTR Valuation](analysis/TTR_VALUATION.md)** — Global tokenizable asset value (~$890T, 0.002% penetration)
- **[Africa Deep Dive](analysis/deep-dives/africa/REPORT.md)** — Mobile money capital, M-Pesa pioneer, 3.9% of global TPS
- **[Middle East Deep Dive](analysis/deep-dives/middle-east/REPORT.md)** — Africa inverted: low count, extreme value (SWFs, oil, remittance origin), 1.1% of global TPS
- **[Opaque Markets](analysis/deep-dives/opaque-markets/REPORT.md)** — What the Big Number misses: shadow banking, dark pools, hawala, e-CNY
- **[Insurance Claims Deep Dive](analysis/deep-dives/insurance-claims/REPORT.md)** — The payout lifecycle: ~1,110 TPS of messages, ~95 TPS of net-new money
- **[Remittance Corridors](analysis/deep-dives/remittance-corridors/REPORT.md)** — Top 10 flows (~18.7 TPS), the Gulf engine room, the hawala shadow
- **[Methodology Paper](analysis/METHODOLOGY_PAPER.md)** — Formal citable research methodology
- **[Data Dictionary](analysis/DATA_DICTIONARY.md)** — Schema documentation for all data.json files
- **[SLE Framework](souls/RECRUITER.md)** — 17 expert personas behind the research

## License

Research outputs: CC BY 4.0. Code: MIT.
