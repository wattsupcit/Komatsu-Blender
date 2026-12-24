Ricks Clips kit: the scripts behind "The Captain Who Poured Oil On The Storm" (v7).
  kit/            fable-kit parts (part_head, part_world, part_camcard, part_tail, gen.py, cast.py)
  w_*.py          world: ship, rival ship, details, wreck+harbour, materials, sky, lights
  c_*.py          Char class (2D cards), fx cards, looks
  s_full.py       the one-take scene: BEATS camera, performances, wave, smash, oil stream
  cast_*.py       character art (SVG -> painted PNG), pour + rowing poses, hue-copied extras
  assemble_full.py  joins everything into build_full_<tag>.py + zip
  post_full.py    grade, 1-2 word captions, SFX, mix, loudness
  build_full_f16.py the final build script (reference)
