JOB = "__JOB__"   # folder name under jobs/

from google.colab import drive
drive.mount("/content/drive")   # tap Allow

import subprocess, time, glob
def sh(c): subprocess.run(c, shell=True, check=True)
sh("nvidia-smi -L")
sh("apt-get -qq update && apt-get -qq install -y libgl1 libegl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 libxkbcommon0 > /dev/null")
# graphics drivers Eevee needs (best effort; the result is checked below)
ver = subprocess.check_output("nvidia-smi --query-gpu=driver_version --format=csv,noheader", shell=True, text=True).split(".")[0]
subprocess.run(f"apt-get -qq install -y libnvidia-gl-{ver} > /dev/null", shell=True)
sh("""mkdir -p /usr/share/glvnd/egl_vendor.d && echo '{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json""")
sh("rm -rf /content/r /content/venv && git clone -q --depth 1 https://github.com/wattsupcit/Komatsu-Blender-Workshop /content/r")
sh("pip -q install uv && uv venv -q -p 3.11 /content/venv && uv pip install -q -p /content/venv/bin/python bpy==4.5.4 pillow numpy")

import os, re, shutil
from google.colab import drive

J = f"/content/r/jobs/{JOB}"
assert os.path.exists(f"{J}/story.py"), f"no story.py in jobs/{JOB}"
TOTAL = int(re.search(r"TOTAL\s*=\s*([0-9]+)", open(f"{J}/story.py").read()).group(1))

# one folder per version of the job + engine, so old frames are never mixed with new ones
key = subprocess.check_output(f"cd /content/r && git rev-parse HEAD:jobs/{JOB} HEAD:kit | sha1sum", shell=True, text=True)[:8]
D = f"/content/drive/MyDrive/forge_renders/{JOB}-{key}"
os.makedirs(f"{D}/frames", exist_ok=True)
F = "/content/frames"; shutil.rmtree(F, ignore_errors=True); os.makedirs(F)

todo = [i for i in range(TOTAL) if not os.path.exists(f"{D}/frames/f{i:04d}.png")]
print(f"{TOTAL - len(todo)} of {TOTAL} frames already saved")
for k in range(0, len(todo), 100):
    part = todo[k:k+100]
    t = time.time()
    r = subprocess.run(f"cd /content/r && /content/venv/bin/python kit/render.py {JOB} --engine eevee --frames {','.join(map(str, part))} --out {F} > log.txt 2>&1", shell=True)
    if r.returncode:
        print(open("/content/r/log.txt").read()[-3000:])   # shows the real reason
        raise SystemExit("Render failed")
    assert "llvmpipe" not in open("/content/r/log.txt").read(), "Graphics card not used"
    for i in part:
        shutil.copy(f"{F}/f{i:04d}.png", f"{D}/frames/tmp.png")
        os.replace(f"{D}/frames/tmp.png", f"{D}/frames/f{i:04d}.png")
    left = len(todo) - k - len(part)
    print(f"saved {TOTAL - left}/{TOTAL}, about {left * (time.time() - t) / len(part) / 60:.0f} min left")

print("Making the MP4...")
for i in range(TOTAL):
    if not os.path.exists(f"{F}/f{i:04d}.png"):
        shutil.copy(f"{D}/frames/f{i:04d}.png", f"{F}/f{i:04d}.png")

mix = f"{J}/mix_raw.wav"
if not os.path.exists(mix) and os.path.exists(f"{J}/voice.mp3"):
    if os.path.exists(f"{J}/music.wav") and os.path.exists(f"{J}/sfx.wav"):
        sh(f"cd /content/r && /content/venv/bin/python tools/mix.py {J}/voice.mp3 {J}/music.wav {J}/sfx.wav {mix}")
    else:
        sh(f"ffmpeg -v error -y -i {J}/voice.mp3 -ac 1 -ar 48000 {mix}")
audio, extra = "", ""
if os.path.exists(mix):
    sh(f"ffmpeg -v error -y -i {mix} -af loudnorm=I=-14:TP=-1.5:LRA=7 -ar 48000 -ac 2 /content/mix.wav")
    audio, extra = "-i /content/mix.wav", "-map 0:v:0 -map 1:a:0 -c:a aac -b:a 192k -shortest"
sh(f"ffmpeg -v error -y -framerate 30 -i {F}/f%04d.png {audio} {extra} -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart /content/{JOB}.mp4")
shutil.copy(f"/content/{JOB}.mp4", f"{D}/{JOB}.mp4")
drive.flush_and_unmount()
print(f"DONE. In Google Drive: forge_renders/{JOB}-{key}/{JOB}.mp4")

# Only reached when the MP4 is safely in Drive (a failed render stops above), so free the GPU.
print("Disconnecting the runtime to stop using compute units...")
time.sleep(30)   # give the messages above time to show
from google.colab import runtime
runtime.unassign()
