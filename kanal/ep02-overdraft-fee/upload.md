# Upload – Episode 2 (YouTube Studio)

**Nothing is uploaded until Noah says yes.** Packaging via `/yt-package`, description and tags via `/yt-seo`.

## Title (`title.py` 100/100, 31 chars)
Why Your $6 Coffee Cost You $41

Runners-up: "Why Being $4 Short Costs You $35" (100), "Why Overdraft Fees Cost You $105 a Day" (100; carries the search word "overdraft"). The series working title "The Overdraft Fee That Costs More Than Your Coffee" scored 76 (no number, mobile feed cuts after "Than…").

## Thumbnail (pairing linted: different words, same promise)
Text: **$4 SHORT?** (2 words; "$4" in warning red). Brief: shocked CHECKING receipt character (dot eyes, wavy mouth) showing BALANCE −$4.00 and a big red OVERDRAFT FEE $35.00 circled in red pen; paper ground with grain, text upper third in Anton. File: `out/thumbnail.png` (1080×1920, RGB).

## Description
```
An overdraft fee often doesn't care how short you are: at many banks it's a flat fee of about $35 per item, so a $6 coffee with $4 missing can cost you $41 – and three swipes in one day can cost $105. Here's how the overdraft trap works, and the opt-in rule that lets your debit card simply decline instead.

Example assumptions: $2 balance, $6 coffee, and a bank that charges $35 per item, up to 3 a day, with no small-overdraft cushion. Many big banks waive small overdrafts ($10–$50 cushions), charge $10, or charge nothing; terms change.

Sources:
CFPB – overdraft and NSF fees at large banks (median overdraft fee $35): https://files.consumerfinance.gov/f/documents/cfpb_overdraft-nsf-report_2023-12.pdf
CFPB – small debit purchases and overdraft fees ($24, 3 days, ~17,000% APR): https://www.consumerfinance.gov/about-us/newsroom/cfpb-finds-small-debit-purchases-lead-to-expensive-overdraft-charges/
Congressional Research Service – Congress repeals the CFPB overdraft rule (2025): https://www.everycrsreport.com/reports/IN12513.html
Bank of America $410M high-to-low reordering settlement (2011): https://www.nbcnews.com/id/wbna45198766
Regulation E opt-in rule for ATM and one-time debit card overdrafts: https://www.consumerfinance.gov/rules-policy/regulations/1005/17/
Bankrate 2025 checking account survey (average overdraft fee $26.77): https://www.bankrate.com/banking/checking/checking-account-survey/

Not financial advice. General information only.

#overdraft #bankfees #personalfinance #money #shorts
```

## Tags (disambiguation only)
overdraft fee, overdraft fees, overdraft trap, bank fees, checking account, debit card overdraft, opt out of overdraft, overdraft protection, Regulation E, CFPB overdraft rule, high to low posting, personal finance, money

## Query test
| Query this should win | In title? | In first two description lines? |
|---|---|---|
| overdraft fee | no | yes |
| how to avoid overdraft fees | no | yes ("opt-in rule … decline instead") |
| why is the overdraft fee $35 | no ("$41" / coffee) | yes ("flat fee of about $35 per item") |

Title does not carry "overdraft"; acceptable because Shorts are mostly found in the feed, not search. If search matters more, use the runner-up "Why Overdraft Fees Cost You $105 a Day".

## Chapters / Shorts check
`/yt-chapters`: not applicable for Shorts (Shorts do not show chapters; `chapters.py` found 4 valid boundaries, kept only as a note). `/yt-shorts`: not applicable for Shorts (it cuts Shorts out of long videos; this is already a 64 s Short).

## YouTube Studio settings
| Field | Entry |
|---|---|
| Video | `out/ep02.mp4` (1080×1920, < 3 min → Short) |
| Thumbnail | `out/thumbnail.png` |
| Captions | upload `out/ep02.srt` (Subtitles → Add → Upload file → "With timing"), language English |
| Audience | "No, it's not made for kids" |
| Altered or synthetic content | **Yes** – the narrator is a realistic synthetic voice; visuals are clearly animated |
| Paid promotion | no |
| Category | Education |
| Video language | English |
| Comments | on, hold potentially inappropriate comments for review |
| Visibility | Schedule: publish 2026-12-09, 19:00 ET (01:00 Berlin on 2026-12-10) |
