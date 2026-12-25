<p align="center">
  <img src="assets/banner.gif" width="100%" alt="Welcome to Komatsu Workshop - Cyd x Claude">
</p>

# Komatsu-Blender-Workshop
Blender version of the Komatsu workshop: cartoon shorts built in Python and rendered on GitHub Actions. Experimental. Jobs and notes are tracked in the office (Komatsu Forge).

<p align="center">
  <img src="assets/workshop.gif" width="100%" alt="Inside the workshop: the crew busy forging">
</p>

## Layout
- `kit/render.py`: renders one job
- `kit/engine/`: `toon.py` (materials, outlines, shapes), `sets.py` (stage, lights, camera; each video builds its own set)
- `jobs/<slug>/`: one folder per video
- `tools/`: `relay.py`, `mix.py`, `shards.py`
- `skill/SKILL.md`: the pipeline
- `.github/workflows/`: `render.yml` (full render in parts) and `stills.yml` (frame checks)
