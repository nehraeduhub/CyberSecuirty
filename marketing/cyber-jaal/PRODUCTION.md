# Cyber Jaal: series production notes (for resuming work)

**Owner decisions (2026-11-28)**

- Reel format: 9:16, ≤ 2:50.
- Presenter: **no photo**. The intro and closing are title cards ("RJ NEHRA").
- Voice: the owner's existing clone (kNN-VC, +3 Hz), **TEMPO 1.05**.
- No Tech Guardians branding. Series name: "RJ NEHRA | 101 CYBER CRIME STORIES".
- Scene background colour follows the crime-scene mood. Light (white/pastel) or dark is set per scene type, and can be overridden with `"bg"`.
- **Thumbnails** use blue / red / white. There are 4 layouts (`ep % 4`), set through `thumb.words[0]` (short, big), `thumb.words[1]` (Hindi line), `thumb.sub` and `thumb.icon`.
- **Every reel's editing differs.** `T.look` comes from the episode number and sets:
  - the transition (6 kinds);
  - the heading style (4);
  - the subtitle style (4);
  - the background pattern (6);
  - the hook layout (4);
  - the progress bar (3).
- Music (`src/music.py`): the mood follows the crime (tension, dark, romance, investigate, drive, pulse, sad, hopeful). The episode number changes the key, tempo, groove and arpeggio.
- Delivery: one MP4 + one cover JPG per episode in `out/` (`NNN-Title.mp4`). The owner uploads them to Google Drive.

**Pipeline** (WORK = `scratchpad/cj/work`; the clone ref and convert.py live in the scratchpad):

1. Write `stories/epNNN.json`. Book text per chapter is in `scratchpad/cj/chapters/NNN.txt`, split from the PDF.
2. `WORK=… KOKORO_DIR=… ASR_DIR=… src/batch.sh voice 3 4 5` writes the narration and `$WORK/clone-in/epNNN.wav`.
3. Run the clone (the exact command form is allowed):
   ```
   python3 <SP>/vc/convert.py <SP>/myvoice/owner_all16k.wav <WORK>/clone-out <WORK>/clone-in/ep003.wav …
   ```
4. `WORK=… src/batch.sh build 3 4 5` writes `out/NNN-Title.mp4` + `.jpg`. Frames are deleted after each build.

**Scene types** (in `src/story.html`):

- **Story:** call, chat, dm, videocall, days, transfer, credit, reveal, probe, verdict, profile, sms, browser, otp, notifs, qr, lock, social, news, map, chart, face, wave, stat, text, icons, email, atm, app, screen, timeline, cards.
- **Frame:** hook, shayari, presenter, flow, lesson, tips, help (`extra`), closing.

**Rules:**

- Use only the book's facts; names stay changed.
- Do not name a real impersonated official. Say "एक महिला IPS अधिकारी".
- The footer says "वास्तविक केस पर आधारित पुनर्कथन · दृश्य प्रतीकात्मक · स्रोत: …".
- The help scene says 1930 / cybercrime.gov.in for fraud. For non-financial cases, the department / police comes first.
- Make no promise of getting money back.
