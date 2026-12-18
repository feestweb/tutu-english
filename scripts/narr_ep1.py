import subprocess, os, imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
D = r"C:\Users\Administrator\AppData\Local\Doubao\User Data\Profile 3\.doubao\agent_mode\workspace\.sessions\38460853545454850\agents\m_0cwrklzs5JK\ep1"

def run(args):
    p = subprocess.run([FF, "-y"] + args, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if p.returncode != 0:
        print("ERR", p.stderr[-600:])

# 1) 按时间轴合成整条旁白
fg = ("[0:a]adelay=800|800[x1];"
      "[1:a]adelay=4200|4200[x2];"
      "[2:a]adelay=6000|6000[x3];"
      "[3:a]adelay=10000|10000[x4];"
      "[x1][x2][x3][x4]amix=inputs=4:duration=longest:normalize=0,volume=1.0,apad[a]")
run(["-i", os.path.join(D, "a1t.wav"), "-i", os.path.join(D, "a2t.wav"),
     "-i", os.path.join(D, "a3t.wav"), "-i", os.path.join(D, "a4t.wav"),
     "-filter_complex", fg, "-map", "[a]", "-t", "14.08",
     "-ar", "44100", "-ac", "1", os.path.join(D, "narration.wav")])

# 2) 按镜头切点 8.04 切成两段，分别作为两段的驱动音频
run(["-i", os.path.join(D, "narration.wav"), "-t", "8.04", os.path.join(D, "n1.wav")])
run(["-i", os.path.join(D, "narration.wav"), "-ss", "8.04", os.path.join(D, "n2.wav")])

for f in ["narration.wav", "n1.wav", "n2.wav"]:
    p = os.path.join(D, f)
    if os.path.exists(p):
        print(f, round(os.path.getsize(p) / 1024, 1), "KB")
