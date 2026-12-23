# Fixed-income maturity ladder audit

A bond ladder may look adequately funded in total but miss a liability date before a large redemption. This tool puts explicit principal and coupon receipts into dated liability buckets, carries cash forward and reports uncovered obligations instead of treating all holdings as available cash.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python fixed_income_ladder_audit.py example.json
```

The example starts with 10 cash. Holding A redeems 50 and pays 5 in June; holding B pays 4 in December but redeems its 100 principal next January. June requires 50 and December requires 40. Output:

| Bucket end | Principal | Coupon | Required | Ending cash | Shortfall |
|---|---:|---:|---:|---:|---:|
| 2026-06-30 | 50 | 5 | 50 | 15 | 0 |
| 2026-12-31 | 0 | 4 | 40 | -21 | 21 |

The 100 principal is reported separately as after horizon.

## Conventions and limits

Bucket ends are inclusive; previous bucket ends do not overlap. Supply principal at maturity and coupons separately, in one currency. Shortfalls carry forward rather than creating an implicit credit line. The result checks only bucket-level cash, not day-by-day timing within each bucket, calls, defaults, reinvestment or settlement risk.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
