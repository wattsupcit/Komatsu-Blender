<p align="center">
  <img src="assets/banner.gif" width="100%" alt="Welcome to Komatsu Workshop - Cyd x Claude">
</p>

# Komatsu-Blender
Blender version of the Komatsu workshop: cartoon shorts built in Python and rendered on GitHub Actions. Experimental. The office (Komatsu Forge) is not connected yet.

<p align="center">
  <img src="assets/workshop.gif" width="100%" alt="Inside the workshop: the crew busy forging">
</p>

## Layout
- `kit/render.py`: renders one job
- `kit/engine/`: `toon.py` (materials, outlines, shapes), `cast.py` (characters), `sets.py` (sets, lights, camera)
- `jobs/<slug>/`: one folder per video
- `tools/`: `relay.py`, `mix.py`, `shards.py`
- `skill/SKILL.md`: the pipeline
- `.github/workflows/`: `render.yml` (full render in parts) and `stills.yml` (frame checks)
