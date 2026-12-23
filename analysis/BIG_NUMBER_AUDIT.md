---
title: "We Audited Our Own Big Number"
parent: Cross-Cutting Analysis
grand_parent: Explore
nav_order: 1
---

# We Audited Our Own Big Number

For nine months this project said the world runs on **73,750 financial transactions per second**.
On 22 December 2026 we checked that figure against its own inputs. It was wrong in four ways.
The corrected figure is **~98,500**, with a 90% range of 83,000 to 101,000.

## What changed

| Step | Change (TPS) | Running total |
|---|---:|---:|
| Published v1 (tool output) | | 73,716 |
| Derivatives moved to a calendar clock | −2,994 | 70,722 |
| Equities moved to a calendar clock | −1,550 | 69,172 |
| Forex moved to a calendar clock | −39 | 69,133 |
| Commodities removed, already inside derivatives | −330 | 68,803 |
| China wallets corrected from 280B to 1,340B a year | +33,612 | 102,415 |
| China wallet payments funded by UnionPay cards removed | −3,916 | 98,499 |
| Rounding in stored rates | +12 | **98,511** |

## The four errors

### 1. China's wallets were undercounted almost fivefold

We used 280B payments a year, credited to the People's Bank of China (PBOC) through a secondary
source. PBOC's [2024 annual payment report](https://nanjing.pbc.gov.cn/zhifujiesuansi/128525/128545/128643/5589365/2025021417373037368.pdf)
says non-bank payment institutions, the group that includes Alipay and WeChat Pay, processed
**1.34 trillion** online payments:

> 2024 年，非银行支付机构处理网络支付业务 1.34 万亿笔，金额 331.68 万亿元。

The 280B matches no line we found in that report. The nearest is mobile payments made through
*banks*, at 211B. Our own capsule said the wallet count was "harder to extract", and a dashboard
hypothesis said finding it would take a forensic audit. It is one sentence in a public PDF.
PBOC's [2025 report](https://nanjing.pbc.gov.cn/zhifujiesuansi/128525/128545/128643/2026021217345429754/2026021217343023236.pdf)
gives 1.33 trillion, so 2024 was not a one-off.

### 2. The total mixed two clocks

Derivatives, equities, commodities and forex were divided by trading hours or trading days.
Nearly everything else was divided by all 31.5 million seconds in a year. Those rates cannot be added together.
Every rate is now the annual total divided by 31,536,000.

### 3. Commodities were counted twice

The commodities capsule was calculated as about 3% of the Futures Industry Association (FIA)
derivatives total. That same total was already counted in full as derivatives.

### 4. Crypto exchange volume and rate disagreed

The stored rate, 3,210 TPS, had wash trading removed. The stored annual volume, 120B, did not.
The rate was right, so the volume is now 101.2B. This did not move the total.

Our first pass at this audit got it backwards and "corrected" the rate upwards. Reading the
capsule's workings caught it.

## What we still don't know

- **How much China wallet volume overlaps with cards.** PBOC doesn't publish it. We assume half
  of UnionPay's 247B card payments were started in a wallet. The low case removes all of
  UnionPay, and counts only the 1.03T payments cleared through NetsUnion, the wallet-to-bank
  clearing house.
- **What a China wallet payment is.** Since 2023 PBOC's count includes transfers as well as
  purchases. No split is published.
- **How many derivatives trades there are.** FIA counts contracts, and one trade can cover many.
  6,511 TPS is an upper bound. Our low case assumes five contracts per trade, which is a guess.
- **133B "other wallets".** This was a plug with no source, and still is.

Wallets drive **83%** of the remaining uncertainty, so that is where the next research should go.
The range draws each category independently. If the errors all pointed the same way, the total
could be anywhere from 67,000 to 113,000.

## What has not been restated

Country shares, peak load, scenarios, the MEST cost papers and the DLT comparison still use v1.
Each page now says so.

MEST was updated by arithmetic only, from 545,000 to 664,000 per second. Its multipliers are
hand-counted and have not been checked against real transactions.

The base year stays 2024. It dates quickly: FIA reports that
[2025 derivatives volume fell 42%](https://www.fia.org/marketvoice/articles/global-etd-trading-fell-2025-india-crackdown-hits-options-volume)
to 119.3B contracts.

## The growth series, rebuilt

v1 said gross throughput grew 6.7× from 2015 to 2025. Rebuilt from published yearly counts, the
de-duplicated total grew **about 5.6× from 2015 to 2024**, from ~17,700 to ~98,500 TPS. That is
about 21% a year. China's wallets supply 45% of the increase. Without them, growth is 3.85×.

The rebuild found two more v1 errors. Card payments for 2021 were given as 467B, which is
Nilson's figure for 2020. Real-time payments for 2019 to 2022 were labelled "ACI Worldwide" but
did not match ACI's published counts: 105B against 70.3B in 2020, for example.

It also found a weak input inside the headline. The 378B real-time payments for 2024 is **our own
estimate**: ACI's 266.2B for 2023, times 1.42. ACI did not publish it. We have relabelled it and
left the headline unchanged until a published 2024 count is found.

See [the series](timeseries/TIMESERIES.md) for the method and its limits.

## Why nobody noticed

The validation step checked that a source field was filled in. It never checked that the source
said what we claimed, that the units matched, or that the rates shared a clock. Fourteen research
runs added new pages on top of the errors.

`tools/number_gates.py` now runs on every change and fails the build when:

- a rate doesn't equal its annual total divided by the seconds in a year
- a total doesn't say what it counts
- something declared a subset still adds to the headline
- a reviewed input has no quote and direct link
- a page quotes a headline the data no longer supports

These gates would have caught the clock error. They would have caught commodities only if its
overlap had been declared, and it wasn't. They could not have caught the China error by
themselves: that took opening the source.

Reproduce it:

```bash
python3 tools/big_number.py                 # the total
python3 tools/big_number.py --error-budget  # what drives the uncertainty
python3 tools/number_gates.py               # the gates
python3 tools/growth_series.py              # the yearly series
```
