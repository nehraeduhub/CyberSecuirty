# Voice-over clips

Every line the game speaks comes from a pre-recorded clip (kept in `tools/voice/clips/`, served from packs in `audio/`). The clips are made with
[Piper](https://github.com/rhasspy/piper), a free, open-source text-to-speech engine that runs offline.
No paid service or API key is needed, now or later.

If a line has no clip (for example a sentence with today's date in it), the game falls back to the
device's own voice (Hindi, or Indian English in the English version), so nothing goes silent.

## Languages

The game can be played in Hindi or English (picked on the start screen). Each language has its own clips:
a line carries `lang` in `lines.json`, and `build.py` picks the voice by language.

| Hindi voice | English voice used for the same profiles |
|---|---|
| pratham (male) | `en_US-arctic-medium`, speaker `ksp` (Indian English, male) |
| priyamvada (female) | `en_US-l2arctic-medium`, speaker `SVBI` (Hindi-speaking woman, English) |

The English text itself is made by `tools/i18n` (see its README).

## Speakers (the English voices get the same pitch and speed changes)

| Profile | Who | Piper voice | Change |
|---|---|---|---|
| `nar` | Quiz reader (final raid question-answer scene) and the case reel narrator; other instructions are shown as text | priyamvada (female) | none |
| `f` | Inspector Meera, wife, bank, 112 | priyamvada | pitch ×1.05 |
| `girl` | Daughter Anjali, Priya | priyamvada | pitch ×1.15, faster |
| `ivr` | 1930 / 100 helpline | priyamvada | phone-line filter |
| `me` | The player (Ramesh, Amit, Vinod, Mahesh) | pratham (male) | none |
| `mef` | The player when the hero is a woman (Anjali, Lakshmi) | priyamvada | pitch ×1.02 |
| `boy` | Son Arjun, Rohan | pratham | pitch ×1.12, faster |
| `fscam` | Woman scam caller | priyamvada | pitch ×0.97, phone-line filter |
| `m` | Rickshaw driver, Raju | pratham | pitch ×0.95 |
| `cop` | Head Constable Yadav | pratham | pitch ×0.92 |
| `old` | Sharma ji, Master ji | pratham | pitch ×0.90, slower |
| `scam` | Scam caller | pratham | pitch ×0.88, phone-line filter |
| `boss` | Fake IPS officer | pratham | pitch ×0.82, slower |

## Rebuild after changing any text

```bash
./build.sh
```

This does three things:

1. `collect.js` gathers every spoken line into `lines.json`:
   - It walks the data of every case (`js/case1.js` … `js/case6.js`): calls, NPC dialogs at every chapter, the final raid, the quiz and the case reel.
   - It does this twice, once per language (`js/` for Hindi, `js/en/` for English).
   - It runs inside a headless browser with the voice engine in dry mode, so the clip keys match the game.
2. `build.py` turns each line into a clip, `tools/voice/clips/<id>.mp3`.
   - Clips that already exist are kept.
   - Delete `tools/voice/clips/` to redo all of them, for example after changing a speaker profile.
3. `build.py` then joins the clips the game uses into packs of about 1 MB, `audio/v<n>-<hash>.mp3` (joined mp3 frames, itself a playable mp3),
   and writes `js/voice-index.js` with each clip's pack, offset and length.
   - The game fetches a pack the first time one of its clips plays.
   - A few packs load faster than hundreds of small files and keep the game easy to host.

The first run downloads the four voices (about 250 MB) from huggingface.co into `tools/voice/.voices/`.
Set `THREE_JS=/path/to/three.min.js` if the Three.js CDN is not reachable while collecting.

## Pronunciation

Text is read through `CJ.sayable()` in `js/voice.js` before it is spoken:

- Helpline, phone, account and UTR numbers are read digit by digit.
- Rupee amounts are read the Indian way ("2 लाख रुपये").
- Abbreviations are spelt out in Hindi letters ("एफ आई आर").
- Websites are read with "डॉट".
- In English the same rules apply ("one nine three zero", "2 lakh rupees", "F I R", "dot").

To fix how a word sounds, add it to the `WORDS` list there and rebuild.

## Licence

The English voices: CMU ARCTIC (speaker `ksp`) may be used for any purpose with credit;
L2-ARCTIC (speaker `SVBI`) is [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), non-commercial with credit.

The Piper Hindi voices `pratham` and `priyamvada` are licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). That means:

- Credit them (the game's lobby already does).
- Use them only non-commercially.
- Share the clips under the same licence.

The game is free and non-commercial, so this fits. A paid app or a paid book would need either:

- a voice whose licence allows commercial use, or
- your own recorded voice.

The pipeline above stays the same either way.
