# Funniest Screenshot On Your Phone

[![make.fun](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/ChristaNavisa/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/rank.svg)](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/ChristaNavisa/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/reward.svg)](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

A phone lock screen on payday morning: five bank notifications, four
minutes apart, tell the whole story in numbers.

## The joke

- 9:00 AM — Salary received: +$2,400.00
- 9:01 AM — Rent paid: -$1,850.00
- 9:02 AM — Electric bill: -$212.50
- 9:03 AM — Groceries: -$334.38
- 9:04 AM — Low balance alert: $3.12. Have a great day!

The salary arrives and is gone in four minutes. The maths checks out
exactly (2400.00 - 1850.00 - 212.50 - 334.38 = 3.12), and the bank's
cheerful "Have a great day!" against a $3.12 balance is the punchline.

## How it is made

`main.py` draws the whole screen itself with the Python standard
library only: a small 5x7 bitmap font, a pixel buffer, and a hand-rolled
PNG encoder. No image is read from anywhere, no network, no clock, no
randomness. The program writes one image to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

## Verified

- Output: 576x1024 PNG, 37,118 bytes (gate: at most 1024x1024 and
  1,048,576 bytes).
- Deterministic: two runs produce byte-identical output
  (sha256 `6b470b4926ef5c900201c5ec44329b2ccdf9ad99e9db82340649565e79cd29fd`).
- The picture was viewed and read back: status bar, lock, date, clock,
  all five notifications and the punchline are legible at a glance.
