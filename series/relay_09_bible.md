# RELAY 09 — Season 1 Series Bible

> **Format:** 40–50s Stylized 3D Vertical Shorts (`1080 × 1920`, Blender 4.2 EEVEE Next)  
> **Genre:** Retro-Sci-Fi Mystery / Eerie Thriller / Original Serialized IP  
> **Production Target:** 1 Anchor Episode + 1–2 BTS/Clue Echoes per week (<10 hrs/week solo)

---

## 1. The Logline (High-Concept Hook)

**Relay 09** is a forgotten deep-space listening station at the dark edge of mapped space, scheduled for decommissioning 14 years ago. One lone contractor — **Milo** — was sent on a quiet 30-day solo shift to shut down the receivers and wipe the tape archives.

The problem: the receivers won't stop picking up transmissions from ships that haven't launched yet... **something keeps knocking from the outside of Airlock B... and the digital calendar on Milo's console has been stuck on `DAY 14` for three weeks.**

Every episode is a single **45-second cassette log** (`LOG 01`, `LOG 02`, `LOG 03`...) that delivers a chilling standalone story *while* quietly assembling a bigger Season 1 mystery viewers can dissect frame by frame.

---

## 2. Mascot & Character Spec (Built for Speed + IP Recognition)

### Milo (Operator 09 — Recurring Protagonist)
- **Silhouette:** Slightly chunky, stylized indie proportions (think *Outer Wilds* meets *Wall-E* / *Hollow Knight* in a dimly lit thriller).
- **Helmet / Face Cheat Code:** Oversized retro-futuristic EVA/comm helmet with a **dark smoked visor** and **two clean glowing amber/cyan stylized eyes** (or simple LED visor bars).
  - **Zero lip-sync needed:** All narration plays as an intimate helmet-mic / cassette voiceover.
  - **Instant acting in 2 keyframes:** Head tilt = curiosity; narrowed glowing eyes = dread; complete freeze = terror.
  - **Instant brand recognition:** Viewers recognize Milo's silhouette in 0.5 seconds on the FYP.
- **Starter Pose Library (Build Once, Reuse Forever):**
  1. `Pose_ConsoleIdle` (seated, slight breathing loop)
  2. `Pose_HeadTurnSlow` (turning toward the blast door)
  3. `Pose_LeanInMonitor` (inspecting screen)
  4. `Pose_StandFreeze` (standing stiff, staring)
  5. `Pose_FlashlightRaise` (holding beam forward)
  6. `Pose_TapeInsert` (hand reaching to desk deck)

---

## 3. Signature Visual Lookbook (Fast EEVEE Next in Blender 4.2)

- **Aesthetic:** *Retro-Futuristic Stylized Diorama Noir* — beveled chunky props (CRT monitors, heavy toggle switches, magnetic reel-to-reel tape deck, steel floor grates), low-to-mid poly meshes with subtle procedural grime/roughness.
- **Color Palette (Locked Across Season 1):**
  - **Shadow Base:** Deep cold abyssal teal-black (`#070D14`)
  - **Primary Practical Key:** Warm CRT amber / sodium lamp (`#FF9A3C`)
  - **Anomaly / Danger Accent:** Sickly airlock green (`#2EFF8B`) OR emergency crimson (`#FF2A2A`)
- **Motion Signature:** Animate character motion **on 2s (stepped 12 fps)** inside a 24 fps timeline, while keeping camera drift smooth at 24 fps. Cuts animation labor in half and makes the 3D instantly look handcrafted (zero AI-slop feel).
- **Lighting Shortcuts:**
  - Always use **1 volumetric spot/cone + 1 warm screen bounce + 1 cold rim light**.
  - Let darkness hide unused corners of the room.

---

## 4. The Anchor Set (Reuse Across All of Season 1)

Everything in Season 1 happens inside **one modular 4.5m × 5.5m control booth** (already blocked out in `templates/maizen_tiktok_master.blend`):

1. **The Main Console Desk:** Curved retro desk, glowing CRT monitor, cassette recorder, sticky notes, coffee mug, and the wall-mounted **`DAY 14`** digital clock/calendar.
2. **Airlock Door B (Back Wall):** Heavy steel blast door with a **narrow frosted glass window** and a status indicator bulb (switches between `RED / LOCKED` and `GREEN / OUTER SEAL OPEN`).
3. **The Observation Porthole (Side Wall):** Small reinforced window looking into pitch-black space with one distant pulsing red beacon.
4. **Overhead Cage Lamp:** Swaying/flickering practical ceiling light (gives free visual energy on every shot).

**Asset Rule:** Never build a new room for a single episode. Only create **1 small hero prop** per episode (a handprint decal, a labeled cassette tape, a second coffee mug, a blinking transponder).

---

## 5. Sonic Fingerprint (Audio Formula)

- **Voiceover Chain:** Speak close to the mic, calm and slightly tired (like a late-night radio host who's trying not to panic). Light high-pass filter (~100 Hz) + gentle compression + very subtle warm tape/radio saturation.
- **Signature Opening Beat:** A crisp **0.15s cassette `CLICK`** right on frame 1 as the voiceover begins (becomes Maizen Studios' Pavlovian audio logo).
- **Weaponized Silence:** Drop the low station hum to **complete silence for 0.4s** right before the episode's final twist or reveal sting.

---

## 6. Season 1 Overarching Arc & Easter Egg Map (8 Episodes)

### Hidden Running Clue (Do Not Explain Until Ep 3–4!)
In **every single episode**, the wall display in the background reads **`DAY 14`**, even though Milo's narration says *"Day 14"*, *"Day 15"*, *"Day 19"*, etc. Viewers who spot it will flood the comments and rewatch Episode 1.

| Ep | Title | Core Hook Style (Testing Variable) | New Prop Needed | Mini-Payoff / Lore Breadcrumb |
| :--- | :--- | :--- | :--- | :--- |
| **01** | *The Airlock Rule* | **Rules / Manual Hook** (high curiosity) | Airlock green light + frosted glass palm print | Something is *outside* in vacuum — and knows Milo's name. |
| **02** | *Tape #14* | **Impossible Audio / Object Hook** | Red cassette tape labeled `DO NOT PLAY` | Milo plays a distress tape recorded *tomorrow* — in his own voice. |
| **03** | *The Second Mug* | **Paranoia / Continuity Twist Hook** | Second steaming coffee mug + sticky note | Milo realizes the station isn't empty — *and* first notices the clock stuck on `DAY 14`. |
| **04** | *The Distant Beacon* | **Eerie "What If" / Scale Reveal** | Zoomed porthole radar readout | The blinking light outside isn't a star — it's another Relay 09, 400 meters away. |
| **05** | *Channel Zero* | **Viewer-Theory Payoff / Dialogue Tape** | Oscilloscope waveform screen | Milo sends a signal to the twin station; it answers 3 seconds *before* he presses transmit. |
| **06** | *Power Outage* | **Pure Tension / Flashlight Horror** | Handheld flashlight cone | Lights fail for 20 seconds; Airlock B unlocks itself to 99%, then stops. |
| **07** | *The Previous Operator* | **Lore Deepening / Reveal** | Polaroid / ID badge under console | Milo finds the previous operator's badge — it has his own serial number. |
| **08** | *Day 15 (Season 1 Finale)* | **60–75s Climax & Season 2 Hook** | Airlock door cracking open 6 inches | Milo finally looks through Airlock B — sees himself stepping inside to start Day 14. Clock flips to `DAY 15`. |

---

## 7. Quick Permission to Pivot

Treat this bible as **version 0.1**, not stone tablets:
- If **Episode 2's** audio-horror hook crushes Episode 1's rule hook by 3× in TikTok Studio retention, steer Episodes 4–8 harder into eerie transmissions.
- If viewers obsess over a random background prop (like the coffee mug or the overhead lamp), make it part of the canon.
- **Rule #1 of experimental launch:** Ship Episode 1 imperfectly this week rather than perfecting a bible for a month.
