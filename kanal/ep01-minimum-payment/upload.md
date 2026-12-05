# Upload – Episode 1 (YouTube Studio)

**Nothing is uploaded until Noah says yes.** Packaging via `/yt-package`, description and tags via `/yt-seo`.

## Title (`title.py` 100/100, 39 chars)
Why Paying the Minimum Costs You $8,000

Runners-up: "How Credit Cards Turn $5,000 Into $13,000" (94; mobile feed cuts after "Into…"), "$5,000 on a Card Takes 19 Years to Pay Off" (94).

## Thumbnail (pairing linted: different words, same promise)
Text: **19 YEARS?** (2 words). Brief: aged card character (glasses, grey eyebrows, worried mouth) holding a gold tag "$143/mo" (3 words total: 19 · YEARS? · $143/mo); paper ground, text upper third in Archivo Black, "19" in warning red. File: `out/thumbnail.png`.

## Description
```
Paying only the credit card minimum payment on a $5,000 balance can take about 19 years and cost over $8,000 in interest. Here's how the minimum payment trap works, and the number on your statement that gets you out in 3 years.

Example assumptions: $5,000 balance, 22.36% APR (Fed G.19 average for accounts assessed interest, Q3 2026), minimum = 1% of balance + interest (min. $25), no new purchases. Your card's terms may differ.

Sources:
Federal Reserve G.19 Consumer Credit (credit card APR): https://www.federalreserve.gov/releases/g19/current/
NY Fed Household Debt and Credit Report Q3 2026 ($1.29T card balances): https://bankingjournal.aba.com/2026/11/new-york-fed-total-household-debt-reached-19-1t-in-q3/
CFPB – minimum payment and the 3-year payoff box on your statement: https://www.consumerfinance.gov/ask-cfpb/what-is-the-three-year-payment-information-on-a-credit-card-statement-en-36/
How issuers calculate minimum payments: https://www.nerdwallet.com/credit-cards/learn/credit-card-issuer-minimum-payment

Not financial advice. General information only.

#creditcard #debt #personalfinance #money #shorts
```

## Tags (disambiguation only)
credit card minimum payment, minimum payment trap, credit card interest, credit card debt, APR, how long to pay off credit card, CARD Act, 3 year payoff, personal finance, money

## Query test
| Query this should win | In title? | In first two description lines? |
|---|---|---|
| credit card minimum payment | "Paying the Minimum" (partial) | yes |
| how long to pay off credit card paying minimum | no | yes ("19 years") |
| minimum payment trap | no | yes |

Title only partly carries "credit card"; acceptable because Shorts are mostly found in the feed, not search. If search matters more, use the runner-up "How Credit Cards Turn $5,000 Into $13,000".

## YouTube Studio settings
| Field | Entry |
|---|---|
| Video | `out/ep01.mp4` (1080×1920, < 3 min → Short) |
| Thumbnail | `out/thumbnail.png` |
| Captions | upload `out/ep01.srt` (Subtitles → Add → Upload file → "With timing"), language English |
| Audience | "No, it's not made for kids" |
| Altered or synthetic content | **Yes** – the narrator is a realistic synthetic voice; visuals are clearly animated |
| Paid promotion | no |
| Category | Education |
| Video language | English |
| Comments | on, hold potentially inappropriate comments for review |
| Visibility | Public, or Schedule (US evening, e.g. 7 pm ET) |
