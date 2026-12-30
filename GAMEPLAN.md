# Maizen Studios — TikTok Storytelling Launchpad

Quick-reference studio handbook for shipping original stylized 3D storytelling shorts (`RELAY 09`) on TikTok in **under 10 hours/week**.

---

## Studio Law #1 — The Blender HTML Inspector Law

> **Non-Negotiable Rule:** Whenever any `.blend` file, character rig, prop, lighting preset, or episode scene is created or modified in Maizen Studios, run **`./scripts/sync_studio.sh`** and inspect the result in **[studio.html](studio.html)** (3D GLB turntable + wireframe/clay/AgX shading + EEVEE 9:16 dailies + TikTok safe-zone check) before locking the shot.

- **Open directly (zero server needed):** Double-click `studio.html` (powered by Three.js r188 `AgXToneMapping` + embedded `studio/studio_data.js`).
- **Large asset server (>6 MB GLBs):** Run `./scripts/serve_studio.sh` and open `http://localhost:8090/studio.html`.
- **Resync after any Blender edit:** Run `./scripts/sync_studio.sh`.

---

## Workspace Map

- **[studio.html](studio.html)** — Maizen Studios 3D Inspector (interactive `.glb` viewer for characters/props/scenes, Outliner cutaway toggles, PBR/Clay/Wireframe/Normals modes, real-time & EEVEE lighting dailies, live 9:16 TikTok safe-zone checker, and `.glb` drag-and-drop).
- **[series/relay_09_bible.md](series/relay_09_bible.md)** — Flagship Season 1 IP bible (world, Milo mascot rig spec, visual lookbook, Easter egg map, 8-episode arc).
- **[episodes/](episodes/)** — Ready-to-record scripts, 7-shot Blender storyboards, Echo BTS ideas, and TikTok captions for Episodes 1–3:
  - `ep01_the_airlock_rule/script_and_shots.md`
  - `ep02_tape_14/script_and_shots.md`
  - `ep03_the_second_mug/script_and_shots.md`
- **[templates/maizen_tiktok_master.blend](templates/maizen_tiktok_master.blend)** — Pre-configured Blender 4.2.9 LTS `1080×1920` (9:16) EEVEE Next scene with Relay 09 anchor booth, 3 mood lighting presets, compositor glare/vignette, and TikTok safe-zone camera overlay.
- **[templates/tiktok_safe_zone_1080x1920.png](templates/tiktok_safe_zone_1080x1920.png)** — Transparent 9:16 safe-zone overlay for both Blender and your video editor.
- **[scripts/](scripts/)** — Reproducible Python generators for the safe-zone PNG and master `.blend` scene.
- **[tracker/analytics_log.csv](tracker/analytics_log.csv)** — 90-day TikTok Studio retention & experiment log.

---

## Weekly Solo Production Loop (~8.5–9.5 hrs/week)

1. **Audio-First Lock (~1.5 hrs):** Tweak script -> record 40–50s VO -> add rough SFX/ambience. *Never open Blender until the audio hooks you with your eyes closed.*
2. **Duplicate Master Scene + 1 New Prop (~1.5 hrs):** Copy `templates/maizen_tiktok_master.blend` into the episode folder, add 1 hero prop, block 6–8 cameras, render a viewport playblast timed to audio.
3. **Stylized Animation & Lighting (~3.5 hrs):** Pose/animate Milo on 2s (12 fps stepped), toggle lighting presets (`01_Light_Normal` / `02_Light_AlertRed` / `03_Light_OutageGreen`), hide 1 Easter egg.
4. **EEVEE Render & Final Polish (~1.5 hrs):** Render `1080×1920`, cut tightly in your editor, place captions in the clear safe zone, export clean `.mp4`.
5. **1–2 Free "Echo" Clips + Publish (~0.75–1 hr):** Record a 12s Blender viewport-to-final wipe from the same `.blend` file to post 2–3 days later. Publish Anchor Episode, pin lore comment, reply for 30–60 min.

---

## First-Week Action Checklist (Start Today)

- [ ] Open `episodes/ep01_the_airlock_rule/script_and_shots.md` and read the 43-second script aloud twice (edit any wording so it sounds natural in your voice).
- [ ] Record the rough Episode 1 voiceover on your mic/phone and check timing (~40–45s).
- [ ] Open `templates/maizen_tiktok_master.blend` in Blender 4.2.9 LTS (`Numpad 0` to inspect the 9:16 camera + TikTok safe zone).
- [ ] Refine/replace the starter blockout props & Milo placeholder rig to lock your signature stylized look.
- [ ] Ship **Episode 1** + **1 Blender Breakdown Echo**, then log 48-hour TikTok Studio metrics in `tracker/analytics_log.csv`.
