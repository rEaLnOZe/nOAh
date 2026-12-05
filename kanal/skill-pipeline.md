# Skill pipeline – every episode runs through the youtube-agent-skill

Decided 2026-12-05 (Noah): every skill of the youtube-agent-skill is used for every video, at the point where it has something to work on. Video build stays HyperFrames. Status per episode is tracked in the Zentrale (`kanal/zentrale/build_data.py`, key `skills`).

| # | Skill | When | Input | Output in the repo | Gate |
|---|---|---|---|---|---|
| 1 | `/yt-plan` | weekly (Monday) + when an episode is picked | series-plan.md, capacity | slot + order in series-plan.md | — |
| 2 | `/yt-viral` | per episode, before scripting | topic-specific queries, last 30 days | `epXX/research.md` (outliers for this topic, formula, angle) | angle beats the reference outliers |
| 3 | `/yt-script` | per episode | research.md, bible, voice.md | `epXX/script.md` (5 hooks scored, top 2, full script, sources) | hook ≥ 60 WORKABLE, every number web-checked |
| 4 | `/yt-edit` | after the voice is generated | `out/epXX.srt` (`deadair.py --floor 0.35`) | note in script.md | cut anything that is not a planned breath |
| 5 | `/yt-package` | after build | final video | title + thumbnail pair in upload.md, `title.py` score | title ≥ 90, thumbnail ≤ 3 words, different from title |
| 6 | `/yt-seo` | after packaging | script, title | description, tags, query test in upload.md | first two lines carry the search query |
| 7 | `/yt-chapters` | per episode, check only | srt | "not applicable" note for Shorts | Shorts do not show chapters; real chapters only for a future long-form compilation |
| 8 | `/yt-shorts` | per episode, check only | — | "not applicable" note | it cuts Shorts out of long videos; becomes active when long-form exists |
| 9 | `/yt-comment` | 48 h after upload | pasted comments from Studio | reply drafts for Noah | Noah posts, never auto-posted |
| 10 | `/yt-retention` | 7 days after upload | Studio retention export (CSV/screenshot) | `epXX/retention.md`, fixes for the next episode | — |
| 11 | `/yt-audit` | after every 10 uploads, at least monthly | channel URL | `kanal/audits/YYYY-MM.md` | — |

Honest limits: 7 and 8 have nothing to work on while the channel is Shorts-only, so they are run as a check and logged as "not applicable" rather than forced. 9–11 need a published video and data from YouTube Studio; they are scheduled, not skipped.
