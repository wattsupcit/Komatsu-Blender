# Blender shorts pipeline
Same steps as the JavaScript workshop: agree topic and length, voiceover (ElevenLabs mp3 + SRT), build, review stills and preview, render on the owner's OK, stop, check when asked, "Done" cleans up.

- A video lives in jobs/<slug>/: story.py (TOTAL, setup(), pose(frame); 30 fps), voice.mp3, voice.srt, optional music.wav and sfx.wav.
- Shared characters, sets and helpers live in kit/engine/.
- Stills: tools/relay.py stills <slug> 0,30,60 . Full render: tools/relay.py dispatch <slug> 8
- Frame 9:16; keep faces and props inside the middle 80% width, clear of the top 10% and bottom 20%.
- The repo is public: never commit tokens, keys or private info.
