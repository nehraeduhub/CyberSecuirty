# Cyber Jaal as a phone app (Play Store plan)

“साइबर जाल: ठगी कैसे होती है, कैसे बचें”: a Tech Guardians game, created by RJ Nehra. 20 short cases (2–3 minutes each) are playable now.

The game is already built as an installable web app, so the same files become the Android app later.
This note says what is ready, how to package it, and what to keep in mind while the 101 stories are added.

## What is ready

| Need | How the game does it |
|---|---|
| Installs like an app | `manifest.webmanifest`: name, icons (`assets/icon/`), full screen, landscape |
| Works offline | `sw.js` saves the game (about 10 MB) at install; each voice pack is saved the first time it plays |
| Phone controls | Joystick on the left, action buttons on the right, 🎮 hides them; ✕ folds the objective card |
| Fits small phones | Tested on a Pixel 7 and an iPhone SE, both held sideways; a note asks to turn the phone if it is held upright |
| Feels like a phone | Vibration on a ringing call and on a mistake; full screen when a case starts |
| Grows to 101 cases | A case file loads only when its case is picked (`CJ.loadCase`), so the start stays light |
| No outside servers | Three.js and the fonts are served with the game; nothing is sent anywhere; progress stays on the phone |
| Two languages | Hindi and English, chosen on the start screen |

## Packaging for the Play Store

**Recommended: a Trusted Web Activity (TWA).** The app is a thin Android shell that opens the hosted game full screen.

1. Host the game on HTTPS: Hostinger (step by step in `HOSTINGER.md`), or free static hosting such as GitHub Pages or Cloudflare Pages.
2. Build the Android app with Google's free tool [Bubblewrap](https://github.com/GoogleChromeLabs/bubblewrap):
   `bubblewrap init --manifest https://<your-site>/manifest.webmanifest`, then `bubblewrap build`.
3. Put the `assetlinks.json` that Bubblewrap prints at `https://<your-site>/.well-known/assetlinks.json`.
4. Upload the `.aab` file in the Play Console.

Why a TWA:
- The APK stays tiny.
- New cases reach players without a new Play Store release.
- The voice audio for 101 cases (a few hundred MB in two languages) is downloaded case by case, not inside the APK.

The other choice is Capacitor, which puts every file inside the APK. It works fully offline from the first start.
The catch is size: about 24 MB of voice per 6 cases means 101 cases would go past Play's 200 MB limit unless the audio is downloaded later.

## Play Store checklist

- **Developer account:** a one-time fee of US $25. This is the only cost; hosting and the tools are free.
- **Privacy policy:** a short page saying the app collects no personal data and keeps progress on the device. Play needs its URL.
- **Data safety form:** "No data collected, no data shared".
- **Content rating:** fill in the questionnaire honestly. Some cases deal with sextortion and blackmail (no explicit content), so aim for teens and up. Do not join "Designed for Families".
- **Not a government app:** the game points to 1930, cybercrime.gov.in and Sanchar Saathi, but the listing must not suggest it is made by the government or the police. Keep the start-screen line "All names, numbers and forms are fictional (practice)".
- **Brand names:** the settings guide names WhatsApp, Facebook and Instagram only to show where their settings are. Keep those names and logos out of the app title, icon and screenshots.

## Licences to check before you earn from it

- **3D models and textures:** CC0. Free for any use.
- **Three.js:** MIT. Free for any use.
- **Fonts (Hind, Teko):** SIL Open Font License. Free for any use.
- **Voices:**
  - Piper Hindi voices: CC BY-NC-SA.
  - English female voice (L2-ARCTIC): CC BY-NC.
  - **Non-commercial only.** A free app with no ads and no in-app purchases fits.
  - If the app will ever show ads, cost money, or be sold with the book, first re-record the lines in your own voice, or switch to a voice whose licence allows commercial use. The pipeline in `tools/voice` stays the same.

## Adding a case (on the way to 101)

1. Write `js/caseN.js`, following the existing cases.
2. In `js/data.js`:
   - add the case number to `PLAYABLE`;
   - add its chapter count and minutes to `META`;
   - add its teaser title to `TEASE`.
3. Add its reel to `js/reels.js` and its phone-settings list to `CASES` in `js/guide.js` (reuse the settings in `S`, or add new ones).
4. Rebuild, in this order:
   ```bash
   bash tools/src/build.sh            # js/game.js
   cd tools/i18n && node chunks.js    # then translate the new src/NN.json into en/NN.json
   node build.js -v                   # js/en/
   cd ../voice && ./build.sh          # voice clips, both languages
   node ../app/build-sw.js            # offline file list
   ```
