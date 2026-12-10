# English version (i18n)

The game is written in Hindi. The English version is made from it at build time, so the Hindi code stays the only source.

- `extract.js` finds every JavaScript string (and template text) that contains Hindi in `js/*.js`, using the acorn parser.
- `html.js` finds the Hindi text and `aria-label` / `title` / `placeholder` values in `index.html`.
- `src/NN.json` holds the Hindi strings in chunks; `en/NN.json` holds their translations in the same order.
- `build.js` writes `js/en/*.js` (each Hindi string swapped for its translation) and `js/en/html.js`
  (swaps the page's Hindi text when English is chosen). It warns when a translation drops a `${…}` part or an HTML tag.

The player picks the language on the start screen. It is kept in `localStorage.cjLang`, and `index.html` loads the scripts
from `js/` (Hindi) or `js/en/` (English). `js/voice.js` and `js/voice-index.js` are shared.

## After changing any Hindi text

```bash
npm install                 # once: acorn
bash ../src/build.sh        # rebuild js/game.js first, if tools/src changed
node chunks.js              # writes the strings that have no translation yet to a new src/NN.json
# translate it: en/NN.json, same order, keep ${…}, HTML tags and numbers
node build.js -v            # writes js/en/
../voice/build.sh           # new voice clips for both languages
```
