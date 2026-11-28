## 11. AI image / video prompts

These are for the AI video tool you use. No AI video generator is available in this session, so the sample reel uses motion graphics instead. See §19.

**Character sheet: "Ramesh" (victim, illustrative)**

| Field | Detail |
|---|---|
| Age | 55–60, Indian man |
| Look | Slim, short grey hair, thin moustache, reading glasses |
| Clothes | Beige half-sleeve kurta, then a white vest on days 2–4 |
| Home | Middle-class flat: TV room, wooden sofa, tube light, window with grills, wall calendar |
| Keep the same | Glasses, kurta colour, phone (black Android), window grills |

**"Caller / officer" (illustrative, face never clear)**

- Indian man, 35–45, in a police-style uniform with no real insignia or badge numbers, seated at a desk with a plain blue wall.
- Always shot on a phone screen, slightly pixelated.
- Never show a real police logo.

| # | Type | Prompt (English) |
|---|---|---|
| P1 | AI video, 9:16, 4 s | *Night, dim middle-class Indian living room, a 58-year-old Indian man with short grey hair, thin moustache, reading glasses and beige kurta sits on a wooden sofa; his black Android phone on the table lights up and vibrates; slow push-in from medium to close-up on his worried face lit by the phone screen; cool blue moonlight from a barred window, warm tube light off; realistic, cinematic, shallow depth of field, 35mm, muted colours, no text.* |
| P2 | AI video, 9:16, 4 s | *Close-up of the same man's hand holding a phone, thumb hovering, screen glow on his face, his eyes widen; handheld micro-movement; dark navy shadows, subtle red reflection; realistic; no readable text on screen (screen content added in editing).* |
| P3 | AI image + slow zoom, 9:16 | *Over-the-shoulder shot of the same man on a video call; on the phone a blurred uniformed figure at a desk against a plain blue wall, face not identifiable, no insignia; the man sits upright, frightened; night; cinematic, realistic, 9:16.* |
| P4 | AI video, 9:16, 5 s | *Time-lapse feeling: the same man alone in the same room, curtains closed, a wall calendar, daylight and night alternating through the barred window, he never leaves the sofa, phone always in hand; melancholic, desaturated, slow dolly-out; realistic.* |
| P5 | AI video, 9:16, 4 s | *Extreme close-up of trembling fingers pressing "send" on a phone (screen content blurred), a single tear-drop falls on the table; dark navy and red tones; slow motion; realistic.* |
| P6 | AI image + motion, 9:16 | *The same man sitting on the floor against the sofa at dawn, head in hands, phone face-down beside him; empty room; soft cold light; emotional, realistic, cinematic.* |
| P7 | Thumbnail background, 16:9 | *Dark navy room at night, an old Indian man with reading glasses lit only by a phone screen, shadows of window bars across his face like prison bars, right third empty for the presenter photo; high contrast, cinematic, realistic, no text.* |

**Rules for these prompts:**

- Put no Hindi text inside AI images. All text is added in editing.
- Never show a real police, CBI or ED logo, a real officer's face, or a real document.
- Label every recreation on screen: "प्रतीकात्मक पुनर्कथन".

## 13. Mobile demonstration

- Digital Arrest needs no settings demo. The protection is a behaviour: hang up, verify, tell family.
- Optional (only if you record it on your own phone): Sanchar Saathi app/portal → **Chakshu** → report a suspected fraud call.
  - Menu names can change between app versions. Check them on your phone before recording, and say on screen "मेन्यू के नाम अलग हो सकते हैं".

## 16. Thumbnail (16:9)

| Item | Detail |
|---|---|
| Headline (Hindi) | **"4 दिन घर में कैद"** · small line: "बिना हथकड़ी…" |
| Composition | Left 60%: P7 background (man lit by phone, window-bar shadows). Right 40%: RJ Nehra cut-out photo, serious expression, looking at the camera. |
| Text | "4 दिन" huge in red (Bebas-style), "घर में कैद" white bold Hindi below, top-left. Thin red underline. |
| Series line | Small "RJ NEHRA \| 101 CYBER CRIME STORIES" at the bottom. No Tech Guardians logo or website. |
| Colour | Navy/black base, red accent, high contrast. |

The reel cover (9:16) in `out/` follows the same idea.

## 18. Quality check (episode 1 reel)

| Check | Result |
|---|---|
| Attention in the first 3 s | Yes: question + "4 दिन" slam + flash |
| Reason to watch to the end | Yes: the 4-step "how" and the reveal come late |
| Facts | Only the book's chapter 1 facts: night call, "police HQ", terror-funding claim, WhatsApp FIR, video call in uniform, 4 days, ₹50 lakh, no police/FIR/arrest. Dialogue is the book's literary retelling and is labelled as a retelling. No new facts added. |
| Language | Simple Hindi; English words kept where people use them (FIR, WhatsApp, CBI) |
| Voice | RJ Nehra clone throughout. See the honest note in §19. |
| Music matches the crime | Psychological tension (Digital Arrest); soft under the shayari |
| Every line has a visual | Yes, see the storyboard |
| Characters consistent | Motion graphics: yes. AI scenes: use the character sheet. |
| Mobile demo accurate | None used; no invented menus |
| Subtitles | Hindi, timed to the voice. Words the voice script spells out (एफ़आईआर) are shown as written (FIR). |
| Duration | Under 2:50 (see §2) |
| Vertical edited separately | This sample is built natively for 9:16. The 16:9 version still needs its own edit. |
| Privacy | Name changed ("रमेश"), no real numbers; caller number masked |
| No Tech Guardians branding | None |
| Memorable last line | "जो डराकर पैसे माँगे, वो अधिकारी नहीं — ठग है।" |
| Recovery promise | None; the help scene says report fast and keep evidence |

## 19. What this sample reel is, and what it is not

- **Voice.** It is the voice clone already built in this project (kNN-VC from your recordings, +3 Hz). The words are first spoken by a Kokoro Hindi voice and then converted into your voice. Delivery tags (slow shayari, serious story, firm tips) are applied before the conversion.
  - The clone keeps your timbre, but its rhythm comes from the TTS. Some words can still sound machine-like.
  - The best quality would come from you recording the narration yourself, using this script.
- **Presenter.** There is no presenter video of you yet. Your photo (with the background removed) is used in the intro and closing scenes, with a slow push-in. It is not lip-synced. Record 2 short clips (intro + closing, see §7) and they will replace the photo.
- **AI scenes.** No AI video/image generator is available here. The story is told with motion graphics: phone screens, chat, video call, calendar, bank transfer and the flowchart.
  - Every phone/app screen is a generic illustration, not a real app, and the footer says "दृश्य प्रतीकात्मक".
  - The prompts above (P1–P7) are ready for the AI tool you use. Their clips can be cut into the same timeline.
