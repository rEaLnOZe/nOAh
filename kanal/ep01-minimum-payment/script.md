# Episode 1 – Why Your Credit Card Wants You to Pay Less

System name: **the minimum payment trap**. Target ~65 s. Written with `/yt-script`; hook scored with `hookscore.py`.

## Hooks (top two of five, scored)

| Hook | Score | Formula |
|---|---|---|
| **A (chosen):** "Why does your credit card want you to pay less? Pay the minimum on $5,000 and you lose $8,000 to interest." | 63 WORKABLE (specificity 84, address 100, stakes 62, curiosity 41, brevity 100) | The Question |
| B: "Your credit card wants you to pay less. Do it on $5,000 and you'll lose $8,000 and 19 years." | 56 WORKABLE (curiosity 24) | Unclassified |

The first five drafts all scored WEAK (29–46) on STAKES; adding the cost in dollars fixed it. Hook A uses **The Question**: the title is a paradox (a lender asking for less), sentence 2 proves the payoff exists with a number, and "why" stays open until the turn.

## Script (sentence = voice line; ON SCREEN = picture)

| # | Voice | ON SCREEN |
|---|---|---|
| 1 | Why does your card want you to pay less? | Frame 0: title line top; hero card with a big smile holding a gold tag "MINIMUM DUE". |
| 2 | Pay the minimum on five thousand dollars, and you lose over eight thousand to interest. | "$5,000" stamps on the card; red counter flies up to "$8,000+" with label "interest". Card's smile turns nervous. |
| 3 | Here's how the trap works. | Punch-in; tag swings. |
| 4 | Your statement shows two numbers: what you owe, and a tiny minimum due. | Statement character slides in: big line "Balance $5,000", small line "Minimum due $143". |
| 5 | The minimum feels like the responsible choice. | Hand-cursor taps "Pay minimum"; green check pops. |
| 6 | But look where that payment actually goes. | Check turns grey; the $143 splits into coins. |
| 7 | Ninety-three dollars is interest. | 93 coins-worth (red stack) flies to the bank character. Label "Interest $93". |
| 8 | Only fifty dollars touches your debt. | Small green stack hits the balance bar; bar shrinks a sliver. |
| 9 | Next month, the minimum shrinks with your balance. | Calendar flips FEB → MAR → JUL; tag shrinks $142 → $140 → $135. |
| 10 | So the debt shrinks slower. | Balance bar barely moves. |
| 11 | And slower. | Calendar flips faster; bar almost frozen. |
| 12 | That's the minimum payment trap. | Spiral draws from the bar; name on a gold pill. |
| 13 | Paying only the minimum, that card takes about nineteen years to clear. | Timeline 2026 → 2045 races across; card ages (glasses, cane). Label "Example". |
| 14 | You'd pay back more than thirteen thousand dollars for five. | Stack "$5,000" next to tower "$13,200"; tower grows. |
| 15 | And Americans now carry one point two nine trillion dollars on their cards. | Counter lands on "$1.29 trillion" (unit visible from the first frame) while rows of small card icons fill the frame. |
| 16 | But your statement also hides the way out. | Wipe back to the statement; magnifier glides down. |
| 17 | By law, it has to show what clears your balance in three years. | Highlighted box "Pay $192/mo → paid off in 3 years". |
| 18 | On this card, that's about forty-nine dollars more a month. | "$143" vs "$192", gap labelled "+$49". |
| 19 | Three years instead of nineteen, and around six thousand dollars less interest. | Two full-width timelines: red "19 years" vs green "3 years"; "≈ −$6,300 interest" (caption: "around $6,000"). |
| 20 | The minimum isn't there to finish your debt. | Card from frame 0 reappears, tag in hand. |
| 21 | It's there to make it last. | Tag flips to red "FOREVER" and morphs back into frame 0 (loop). |

Word count: ~190 → runtime at 150 wpm ≈ 76 s, at our ~160 wpm ≈ 70 s. (Upper edge of the bible's 55–75 s; trim lines 10–11 or 15 if the voice runs long.)

## Sources (verified 2026-12-05)

| Number in script | Value | Source | Confidence |
|---|---|---|---|
| APR used in the example | 22.36 % – average APR on accounts assessed interest, Q3 2026 | Federal Reserve G.19 via [LendingTree](https://www.lendingtree.com/credit-cards/study/credit-card-debt-statistics/), [ecmsource](https://ecmsource.com/credit-card-interest-rates/) | good (Fed data; cite G.19 directly before publishing) |
| Minimum rule in the example | greater of $25 or 1 % of balance + interest (common issuer method) | [NerdWallet](https://www.nerdwallet.com/credit-cards/learn/credit-card-issuer-minimum-payment), [Chase](https://chase.com/personal/credit-cards/education/basics/how-to-calculate-your-minimum-credit-card-payment), [TD](https://www.td.com/us/en/personal-banking/learning/borrowing-credit/what-is-a-minimum-payment-on-a-credit-card) | good; methods vary by issuer → labelled "Example" |
| $143 minimum, $93 interest, $50 principal (month 1) | $5,000 × 22.36 %/12 = $93.17; 1 % = $50; min = $143.17 | own calculation | exact for the example |
| ~19 years, >$8,000 interest, >$13,000 total | 231 months; interest $8,241; total $13,241 | own simulation (constant APR, no new charges) | exact for the example |
| 3-year payment $192 (+$49), interest ~$1,908 → ~$6,300 less | amortisation 36 months at 22.36 % | own calculation | exact for the example |
| Statement must show minimum-only payoff time and the 36-month payment | CARD Act disclosure | [CFPB](https://www.consumerfinance.gov/ask-cfpb/what-is-the-minimum-payment-on-a-credit-card-en-36/), [CFPB 3-year box](https://www.consumerfinance.gov/ask-cfpb/what-is-the-three-year-payment-information-on-a-credit-card-statement-en-36/) | good (official) |
| US card balances $1.29 trillion | Q3 2026, NY Fed Household Debt and Credit Report (Nov 10, 2026) | [ABA Banking Journal](https://bankingjournal.aba.com/2026/11/new-york-fed-total-household-debt-reached-19-1t-in-q3/), [Quartz](https://qz.com/credit-card-debt-record-new-york-fed-household-111026) | good |
