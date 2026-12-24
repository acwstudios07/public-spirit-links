# links.acw.studio

The homepage, invite links and website pages for the Public Spirit iPhone app (GitHub Pages, free):

1. `/.well-known/apple-app-site-association`: Apple's file that lets `https://links.acw.studio/coach/<slug>`
   and `https://links.acw.studio/invite/<token>` open the app.
2. A fallback page (`404.html`) for people without the app. GitHub Pages serves it for every
   `/coach/...` and `/invite/...` address. Its text and
   script live in `scripts/make_fallback.py`, which rebuilds it.
3. The website pages, in the approved look (drafts, noindex): `/support.html`, `/privacy.html`,
   `/terms.html`, `/refunds.html`, with the self-hosted font in `fonts/`. Their source is in the
   project files (plan/website/source/build.py); put them here with
   `python3 -I scripts/restyle.py <folder of built pages>`, never by copying: that gives them the homepage's look
   (`page.css`, `page.js`) and stops if a single word would change.
4. The homepage (`/index.html`, approved Dec 23, 2026): Home, About (`/#about`) and Contact (`/#contact`). Written by
   hand, not generated. After editing it run `python3 -I scripts/seal_home.py`, or its style and script are blocked.

## Still to fill in
- In `.well-known/apple-app-site-association`, replace `TEAMID` with the 10-character Apple Team ID,
  and check the bundle ID `studio.acw.publicspirit` once the app ID is registered.
  `scripts/check.sh` fails while `TEAMID` is still there (use `--allow-placeholder` before then).

## Rules
- Static only. Nothing from the address is shown on a page; no analytics, no outside files.
- Never commit an invite token or coach data here.
- `.nojekyll` must stay, or GitHub skips the `.well-known` folder.
