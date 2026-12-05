# Series bible – animated English finance Shorts

Working channel name: **Money Mechanics** (check availability before launch). Everything on the channel is English.
Workflow: research, scripts, packaging, SEO, planning and comments go through the **youtube-agent-skill** (`/yt-viral`, `/yt-script`, `/yt-package`, `/yt-seo`, `/yt-plan`, `/yt-comment`, `/yt-retention`, `/yt-audit`). Video is built with HyperFrames. Voice profile: `kanal/voice.md`.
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

## 4. Look (own identity – not the reference channel's)

Grammar borrowed: flat vector motion design, no photos, no real people, objects with faces, one diagram that grows, a new beat every 2–4 s.
Identity: light paper ground, thick ink outlines, money colours.

| Role | Value |
|---|---|
| Ground | `#F3EDE2` paper, floor/surfaces `#E6DCCB` |
| Ink (outlines, text) | `#1D2130`, 6 px outlines, round corners |
| Money/positive | `#1E9E6A` |
| Gold/highlight | `#F2B33D` |
| Warning/cost | `#E5533C` |
| Cool/neutral | `#5A9BD8` |
| Shadow | flat 8 px offset in ink, no blur |
| Headline face | Archivo Black (bundled), 92–130 px |
| Caption face | Nunito 900 (bundled), 64 px |
| Characters | geometric objects (card, account, calendar, bill, coin) with **two dot eyes + line mouth** |
| Motion | entrances `back.out(1.6)` 0.35 s, wipes or morphs between scenes, punch-in 1.0 → 1.08 on punch lines |
| Safe zone | everything readable between 288 and 1248 px high, 120–888 px wide (780 px below 840) |

Banned: dark purple/space backgrounds, birds, neon glow, photos, stock footage, emojis as icons, bullet slides, three cards in a row.

## 5. Captions
2–4 words per group, word-timed, centred on the graphics axis (x = 504), 1130–1240 px high; numbers and the system's name on a gold pill; uniform 64 px, never auto-shrunk.

## 6. Titles & thumbnails – checked with `/yt-package` (`title.py`)
- Title ≤ 50 characters, a question or paradox with "you/your", a number or a name where possible.
- Thumbnail text ≤ 3 words, different words from the title, same promise.
- Thumbnail: paper ground, one hero object with a clear emotion, text in the upper third.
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
