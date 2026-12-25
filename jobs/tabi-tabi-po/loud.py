"""loud.json: one flag per frame, true while the voice is audible (drives the mouths)."""
import json, subprocess, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/voice.mp3', '-ac', '1', '-ar', '30000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
n = round(len(a)/1000)
rms = [float(np.sqrt(np.mean(a[i*1000:(i+1)*1000]**2))) if i*1000 < len(a) else 0 for i in range(n)]
json.dump([r > .025 for r in rms], open(f'{H}/loud.json', 'w')); print(n, 'frames')
