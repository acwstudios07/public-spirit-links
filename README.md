# links.acw.studio

Serves two things for the Public Spirit iPhone app (GitHub Pages, free):

1. `/.well-known/apple-app-site-association`: Apple's file that lets `https://links.acw.studio/coach/<slug>`
   and `https://links.acw.studio/invite/<token>` open the app.
2. A plain fallback page (`404.html`) for people without the app. GitHub Pages serves it for every
   `/coach/...` and `/invite/...` address. It is a placeholder until the website look is approved.

## Still to fill in
- In `.well-known/apple-app-site-association`, replace `TEAMID` with the 10-character Apple Team ID,
  and check the bundle ID `studio.acw.publicspirit` once the app ID is registered.
  `scripts/check.sh` fails while `TEAMID` is still there (use `--allow-placeholder` before then).

## Rules
- Static only. Nothing from the address is shown on a page; no analytics, no outside files.
- Never commit an invite token or coach data here.
- `.nojekyll` must stay, or GitHub skips the `.well-known` folder.
