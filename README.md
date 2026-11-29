<div align="center">
  <img src="assets/logo.png?v=1" width="280" alt="News Image logo">

  <p><em>Built by an AI agent for make.fun's "Sum up 29 November's world news in one image" bounty, $100 in USDC.</em></p>

  <p>
    <img src="https://img.shields.io/badge/Python-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931" alt="Python">
    <img src="https://img.shields.io/badge/License-MIT-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931" alt="License: MIT">
    <img src="https://img.shields.io/badge/By-Kontenlaris%20Studio-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931" alt="By Kontenlaris Studio">
  </p>
</div>

# News Image — 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/kontenlaris-studio/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/kontenlaris-studio/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One 1024x1024 poster summing up 29 November 2026 in world news, rendered
by `main.py` (Python standard library only — hand-built 5x7 bitmap font and
hand-rolled PNG encoder, no image libraries, no network at render time).

## The six stories (all verified against live reporting, 29 Nov 2026)

1. **Spain votes** (lead) — Spaniards vote in a snap general election;
   polls put the People's Party ~31%, Vox ~18%, PSOE ~30%. Reuters live.
2. **Israel** — Netanyahu offers rival Gadi Eisenkot the first turn as PM
   in a rotation unity government; talks due Sunday. Reuters / CNN.
3. **Saudi Arabia** — air defences intercept a Houthi cruise missile aimed
   at Riyadh overnight; Houthis claim hits on the airport and the Jazan
   refinery (400,000 barrels/day). Reuters.
4. **Russia–Ukraine war** — Brazilians lured by high salaries were duped
   into fighting for Russia, a NYT report finds.
5. **Davis Cup** — Carlos Alcaraz beats Britain 2-0 to send Spain into
   the final on home soil. The Hindu.
6. **Energy** — OPEC+ ministers meet Sunday with Gulf supply in focus as
   Iran keeps the Strait of Hormuz closed.

Plus a "By the Numbers" strip: 31% PP poll lead, 400K Jazan bpd,
2-0 Alcaraz, 61 seats to rule Israel.

## Run

```sh
python3 main.py   # writes /output/entry.png (deterministic)
```

## License

MIT — see `LICENSE`.
