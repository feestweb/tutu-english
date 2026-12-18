import subprocess, os, imageio_ffmpeg, imageio_ffmpeg as iff

FF = imageio_ffmpeg.get_ffmpeg_exe()
d = os.path.dirname(os.path.abspath(__file__))

def run(args):
    p = subprocess.run([FF, "-y"] + args, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if p.returncode != 0:
        print("ERR", " ".join(args))
        print(p.stderr[-800:])
    return p

af = ("silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB:detection=peak,"
      "areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB:detection=peak,"
      "areverse,loudnorm=I=-16:TP=-1.5:LRA=11")

for n in ["a1", "a2", "a3", "a4"]:
    src = os.path.join(d, n + ".mp3")
    dst = os.path.join(d, n + "t.wav")
    run(["-i", src, "-af", af, "-ar", "44100", "-ac", "2", dst])

for f in ["a1t.wav", "a2t.wav", "a3t.wav", "a4t.wav", "vA.mp4", "vB.mp4"]:
    p = os.path.join(d, f)
    if os.path.exists(p):
        try:
            ns, secs = iff.count_frames_and_secs(p)
            print(f, round(secs, 3))
        except Exception as e:
            print(f, "ERR", e)
