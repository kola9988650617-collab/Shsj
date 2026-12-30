# What If Captain America Never Went Back to Peggy? — `gchar` + Blender 4.2 Cycles 3D Movie Studio

Combines exact **2×-supersampled `gchar` stick-bean characters** (casting real ray-traced shadows and receiving Cycles global illumination, just like `marching_bridge.zip`) inside **7 ultra-dense, razor-sharp 3D PBR movie environments** with **true 3D orbital/crane camera movement**, **14 cinematic lighting moods**, and **strictly ZERO captions or on-screen text overlays**.

- **Zero Empty Backgrounds & Zero Blurry DoF (`blender/sets_3d.py`):** Every environment is built from 25–55 sculpted, beveled, procedurally textured 3D meshes (`use_dof = False` so every background beam, pine tree, mountain ridge, Avengers HQ glass tower, holographic war-room console, organic twisted 3D Yggdrasil tree, sunset Latverian colonnade, cluttered Doom laboratory + physical 3D slate chalkboard `2.0024 → 2.0023`, Castle Doom storm fortress, and grand white-and-gold marble Battleworld throne hall renders razor-sharp with true 3D reflections).
- **Dynamic 3D Camera Choreography (`blender/scene.py`):** 14°–24° true 3D orbital camera arcs (`arc_pos`), low-angle tilt-ups, downward landing cranes, fast punch-ins, tracking sweeps, whip-tilts, Dutch tilts, subtle handheld drift, and impact shakes across all **20 shots (25 visual beats)**.
- **Full Audio Bundled:** Your exact **74.06s** ElevenLabs VO (`audio/vo.mp3`) + pre-baked **74.60s** adaptive 3-part score & beat-locked SFX bed (`audio/sfx_bed.wav`), mastered with bloom, lifted blacks, vignette, and `-14 LUFS` loudness normalization (`scripts/finish.sh`).

## 1-Click GitHub Actions Render (Best Quality)
1. Extract with **ZArchiver** (keep `.github/workflows/render.yml`) and push all files to your GitHub repo.
2. Open **Actions** → **Render Cap Never Went Back (gchar 3D Cycles — Best Quality)** → click **Run workflow**.
3. Leave **`mode = full_video`**, **`resolution = 1080`**, and **`samples = 32`** (runs across **20 parallel Cycles runners** with a generous 4-hour safety timeout) → download **`cap-never-went-back-gchar-3d-final`** containing both **`cap-never-went-back-gchar-3d-final.mp4`** and **`qa-contact-sheet.png`**.
