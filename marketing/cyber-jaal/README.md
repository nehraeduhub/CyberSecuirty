# RJ NEHRA | 101 CYBER CRIME STORIES (Cyber Jaal)

These are awareness videos from the book **"साइबर जाल — 101 साइबर अपराध"**, one for each chapter. Each video:

- is at most 2 minutes, 1080×1920 (Reels / Shorts / WhatsApp Status);
- follows the series format: hook → original shayari → RJ Nehra intro → story → how the crime worked (flowchart) → prevention → help → closing;
- is narrated in the owner's voice (existing clone), sped up 5 % (`TEMPO=1.05`);
- has no presenter photo (owner's choice): the intro and closing are title cards;
- has no Tech Guardians branding;
- tells the true story, then the lesson, the ways to stay safe, and help (1930 / cybercrime.gov.in);
- ends with the next story.

- `stories/epNN.json`: one chapter, written as scenes.
  - Each scene has a `type` (call, chat, videocall, days, transfer, reveal, lesson, tips, help, cta), a heading, and the visual's data.
  - `vo` is the narration in Devanagari, with voice direction tags (see `../reels/tools/speak.py`).
- `src/build-story.sh stories/ep01.json <work> out/01-Name.mp4` runs these steps:
  1. narration (Kokoro + QC);
  2. owner's voice (kNN-VC, +3 Hz);
  3. music + sfx;
  4. frames from `src/story.html`;
  5. MP4 + cover JPG.

| # | Chapter | Video |
|---|---|---|
| 1 | Digital Arrest स्कैम: चार दिन की अदृश्य कैद | `out/01-Digital-Arrest-Reel.mp4` (2:41) · `production/EP01-Production-Package.md` |
| 2 | Honey Trap: एक फ्रेंड रिक्वेस्ट की कीमत | `out/02-Honey-Trap-Reel.mp4` (2:37) |
