# Offline tools

Run from the installed skill directory. All six modules accept JSON output. None accesses a network or writes to YouTube. Use only actual data; synthetic fixtures are for tests, not channel claims.

| Task | Command |
|---|---|
| Hook testing | `python3 scripts/yt-script/hookscore.py --hook "Original hook" --json` or supply a text file (one hook per line) |
| Title and thumbnail check | `python3 scripts/yt-package/title.py --title "Title" --thumb "Complement" --json` |
| Edit decisions | `python3 scripts/yt-edit/deadair.py transcript.srt --floor 0.45 --json` |
| Retention | `python3 scripts/yt-retention/retention.py retention.csv --axis percent --duration 46 --hook-window 3 --transcript transcript.srt --json` |
| Channel-relative outliers | `python3 scripts/yt-viral/swipe.py collected.json --min 2 --json` |
| Chapters, mainly longer videos | `python3 scripts/yt-chapters/chapters.py transcript.srt --target 7 --json` |

- Hook scores favor second-person address, stakes and numbers; these are weak signals and can bias against objective documentary intros. Do not claim predictive validity. Use the bundled 21 hook formulas for inspiration, not as a template.
- Title checker uses rough 40/60-character display heuristics, not guarantees. Number and word-overlap warnings are not requirements.
- Edit list is advisory. Overlapping flagged intervals may double-count suggested removed time. Inspect and merge intervals before any actual edit. SRT, VTT and Whisper-style JSON (object or array); parser fixed to accept arrays.
- Adapted retention tool requires explicit percent/seconds axis and actual duration; normalizes to seconds, defaults to a 3-second hook window for Shorts, validates ordered finite positions. CSV must contain exactly the known position and percent still watching columns (header allowed); don't mix percentage points with fractions. Report descriptive values, not cause or guaranteed health. Compare against same-channel comparable Shorts. Original tool's general 30-second window and estimated axis are unsuitable for Shorts.
- Outlier input: array of objects with channel, title, views, url and optionally duration. Collect genuine comparably aged/length videos for fair medians; at least 4 per channel. Do not copy competitor's creative assets or use artificial traffic.
- Chapters are a draft only, not needed for typical Shorts. Retitle, verify actual boundaries and platform requirements before proposing use.
- Upstream source: https://github.com/Jakeschincariol/youtube-agent-skill. License retained. The code was reviewed for local execution and only the above adaptations were made.
