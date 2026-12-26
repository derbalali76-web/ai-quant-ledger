# now-calls-0.1 — written before the test data exists (2026-12-26)

**Owner approved: 2026-12-26.** Nothing in the app or in the frozen record 1.3 changes because of this file.

## What we found, losses included
On 2026-12-26 we replayed the closed trades of record 1.3 (since 2026-12-09) on one-minute prices.

| closed trades, sum of net % | record (hourly bars) | one-minute replay |
|---|---|---|
| crypto, buy (491) | +63.9 | −43.8 |
| crypto, sell then buy back (335) | +57.0 | −47.9 |
| gold, buy (28) | +5.4 | −1.0 |
| gold, sell then buy back (29) | +11.0 | +9.0 |

- **The record's profits are too high.** On an hourly bar it can assume a sale near the top of the hour. The record is
  not edited; this is the correction, in public.
- **The win rate is not evidence of skill.** The target is near (0.65 %) and the exit far (5 %): entering at a random
  hour of the same days also won 84–87 % in crypto.
- These sums are not what a person would earn: nobody can take every trade.

## The hypothesis
Crypto calls that say **now** («buy now» / «sell now») are better than a random hour; calls that wait for a price are
not. In the 16 days above, the «now» calls were 0.18 % (buy) and 0.26 % (sell) per trade better than random hours of the
same asset and day.

**Why this is not yet evidence:** the split was noticed after seeing the results, the period is 16 days, the noise filter
in record 1.3 was itself chosen on 2026-12-24, and the profit alone could be chance (its interval includes zero).

**What the test code says about those same days** (10–23 December, a check of the code, not evidence): 374 calls, entered
5 minutes late: +0.13 % better than a random hour (95 %: +0.02 to +0.21), net +0.05 % per call (−0.21 to +0.24), and one
person with 4 parts would have **lost 2.3 %**. These days would not have passed the test below.

## The test — once, with `test.py` as committed here
- **Calls:** every «now» call in `our_trades_05.jsonl` and `our_sells_06.jsonl` for BTC, ETH, SOL, XRP, BNB, DOGE, opened
  from **2026-12-26 12:00 UTC** to **2027-02-04 00:00 UTC**. None is left out by hand.
- **Entry:** the market price 5 minutes after the call. **Exit:** the record's rule, on one-minute prices. Fees included.
- **Run:** once, on or after 2027-02-07, when the last call has closed.

It passes only if **all** hold:
1. at least 150 calls;
2. better than a random hour of the same asset and day, with the whole 95 % interval above zero (days resampled);
3. average net result per call above zero;
4. one person with capital in 4 parts, awake 08:00–24:00 Algiers, ends above zero with a drop of at most 10 %.

Gold is not tested: it showed no advantage over a random hour. Whatever the result, it is published here.

- **Passed:** «now» calls may become the base of the next record version, if the owner agrees.
- **Failed:** the app stays an analysis tool, with no claim of profit.

Until then, neither the sum of profits nor the win rate is used in marketing.
