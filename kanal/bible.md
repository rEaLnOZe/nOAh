# Series bible – animated English finance Shorts

Channel name: **Tiny Print** (handle `@tinyprint`, checked free on 2026-12-05). Everything on the channel is English.
Workflow: every episode runs through all youtube-agent-skill steps in `kanal/skill-pipeline.md`; research, scripts, packaging, SEO, planning and comments go through the **youtube-agent-skill** (`/yt-viral`, `/yt-script`, `/yt-package`, `/yt-seo`, `/yt-plan`, `/yt-comment`, `/yt-retention`, `/yt-audit`). Video is built with HyperFrames. Voice profile: `kanal/voice.md`.
Evidence: `research-viral.md` (English finance Shorts, ranked by own-channel multiple) and `archive-de/analyse.md` (Kurzgesagt Shorts pattern analysis).

## 1. Format

| Item | Rule |
|---|---|
| Platform | YouTube Shorts (also usable on TikTok/Reels) |
| Canvas | 1080×1920, 30 fps |
| Length | 55–75 s (target 65 s) |
| Words | 150–180 spoken words, 11–17 sentences |
| Pace | 160–180 wpm (reference Shorts: 159–182) |
| Voice | one consistent synthetic English narrator (disclosed as synthetic) |
| Captions | burned in, always |
| Music | own quiet bed, ~20 dB under the voice |
| Address | "you", 8–15× per episode |
| Topic | one money mechanism the viewer is personally inside of |
| Never | personal investment, credit or tax advice; product or bank recommendations; affiliate links |

## 2. Hook rules (0–3 s) – checked with `/yt-script` (`hookscore.py`)

1. **Frame 0 already shows the claim**: title line big + hero object. Never black, never a logo.
2. **Sentence 1 = the title** (or its answer), 4–8 words, finished by 2.0 s.
3. **Sentence 2 starts before 2.6 s** with a promise ("Here's how the trap works.") or a hard verified number.
4. No intro, no greeting, no channel name, no "in this video".
5. The hook is a paradox or a question with stakes for **you**. Write five, score them, keep the top two, pick one.

## 3. Structure

| Time | Block | Content |
|---|---|---|
| 0–3 s | Hook | title sentence + promise/number |
| 3–30 s | Mechanism | a causal chain of 4–6 links, each an everyday moment; the system gets a **name** early ("the minimum payment trap") |
| ~45 % | Turn | "But…": scale-up, counter-calculation or a surprising cause |
| 30–55 s | Proof | 1–3 numbers, each translated: total → per month/day → everyday object |
| 55–65 s | Way out | one neutral, general way out or framing; repeat the system's name |
| last 1–2 s | Close | short punchline that loops back to frame 0; no subscribe ask |

Sentences average 10–14 words; every 3–4 sentences a 3–5-word punch line. Causal chains, not lists. Every number has a source in the episode's `script.md`.

## 4. Look: "Kontoauszug" (statement / receipt) – decided 2026-12-05

Idea: every money system is shown as **printed paper** – statements, receipts, bills, contracts, stamps, a red pen. The channel name is the look: the fine print. Styleframe: `kanal/brand/out/receipt-frame.png`, generator `kanal/brand/brand.html?style=receipt`.

| Role | Value |
|---|---|
| Ground | `#ECE9E2` warm grey paper with fine grain (feTurbulence, opacity ~0.35) |
| Paper objects | `#FFFFFF` receipts/statements with torn zig-zag edges, soft 0 6px 0 shadow `rgba(0,0,0,.12)` |
| Ink | `#151515` (text, lines, dot eyes) |
| Red pen / stamp | `#D7261E` – circles, underlines, stamps, the cost; the ONLY accent colour |
| Positive (way out) | `#151515` text on a white receipt with a black "PAID" stamp – no green |
| Headline face | Anton, uppercase, 110–140 px, tight leading 1.0 |
| Body/receipt face | Courier Prime 700 (receipt rows, labels, numbers), 30–44 px |
| Caption face | Anton 64 px, white on red `#D7261E` block, no rounded corners |
| Characters | paper objects with **two dot eyes + line mouth** (statement, receipt, bill, card printed in black outline on white, calendar page) |
| Motion | rows print line by line like a receipt printer (streaming-text style, 25–40 ms per char or per row), stamps slam in (scale 1.4 → 1, 0.18 s, slight rotate, 2-frame shake), red circles/underlines draw on (stroke-dashoffset 0.35 s), paper slides in/out like a printer feed, punch-in 1.0 → 1.06 on punch lines, numbers tick like a till |
| Transitions | paper feed (scene pushed up out of frame as a new receipt prints in), tear-off, stamp-cut |
| Safe zone | everything readable between 288 and 1248 px high, 120–888 px wide (780 px below 840) |

Banned: dark purple/space backgrounds, birds, neon glow, photos, stock footage, emojis as icons, bullet slides, three cards in a row, gradients, any accent colour other than red.

## 5. Captions
2–4 words per group, word-timed, centred on the graphics axis (x = 504), 1130–1240 px high; Anton 64 px white on a red block; numbers and the system's name get a black block; never auto-shrunk.

## 6. Titles & thumbnails – checked with `/yt-package` (`title.py`)
- Title ≤ 50 characters, a question or paradox with "you/your", a number or a name where possible.
- Thumbnail text ≤ 3 words, different words from the title, same promise.
- Thumbnail: grey paper ground, one printed hero object with a clear emotion, Anton text in the upper third, one red circle or stamp.
- Patterns: "Why Your [thing] Wants You to [lose]", "Is [group] Being [verb]?", "The [named] Trap", "What [X] Really Costs You".
- Avoid "How X Works", ALL-CAPS titles, clickbait that the video doesn't pay off.

## 7. Description & tags – `/yt-seo`
First two lines = what the video gives, in the words people search. Then "Sources:" with links, then "Not financial advice. General information only.", then 3–5 hashtags. Tags only for disambiguation, ≤ 15.

## 8. Originality (monetisation)
Each episode: its own topic, script, scenes and numbers. No templated mass production with swapped words, no reused third-party clips. Only look, voice and structure repeat.

## 9. Checklist per episode
- [ ] hook sentence finished ≤ 2.0 s, sentence 2 starts ≤ 2.6 s
- [ ] frame 0 shows title line + hero object
- [ ] every number verified by web search, source and date in `script.md`
- [ ] no shot longer than 4 s without movement or new information; nothing half-built > 1 s
- [ ] all text inside the safe zone, ≥ 48 px
- [ ] one system, one name, causal chain, turn, way out, loop
- [ ] 55–75 s
- [ ] no individual advice
- [ ] strict viewer review passed (independent reviewer)
