import subprocess, imageio_ffmpeg, os, sys

FF = imageio_ffmpeg.get_ffmpeg_exe()
D = r"C:\Users\Administrator\AppData\Local\Doubao\User Data\Profile 3\.doubao\agent_mode\workspace\.sessions\38460853545454850\agents\m_0cwrklzs5JK\ep1"

filter_graph = (
    "[0:v]scale=1920:1080:flags=lanczos,setsar=1,fps=30[v0];"
    "[1:v]scale=1920:1080:flags=lanczos,setsar=1,fps=30[v1];"
    "[v0][v1]concat=n=2:v=1:a=0[base];"
    "[6:v]scale=-1:104:flags=lanczos,format=rgba,fade=t=in:st=0.40:d=0.40:alpha=1[lg];"
    "[base][2:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,0.60,4.00)'[o1];"
    "[o1][3:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,4.05,5.85)'[o2];"
    "[o2][4:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,5.90,8.90)'[o3];"
    "[o3][5:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,9.60,14.08)'[o4];"
    "[o4][lg]overlay=x=58:y=42:enable='gte(t,0.40)'[vout];"
    "[7:a]adelay=800|800[x1];"
    "[8:a]adelay=4200|4200[x2];"
    "[9:a]adelay=6000|6000[x3];"
    "[10:a]adelay=10000|10000[x4];"
    "[x1][x2][x3][x4]amix=inputs=4:duration=longest:normalize=0,volume=1.0,apad[aout]"
)

args = [FF, "-y",
        "-i", os.path.join(D, "vA.mp4"),
        "-i", os.path.join(D, "vB.mp4"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", os.path.join(D, "s1.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", os.path.join(D, "s2.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", os.path.join(D, "s3.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", os.path.join(D, "s4.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", os.path.join(D, "logo.png"),
        "-i", os.path.join(D, "a1t.wav"),
        "-i", os.path.join(D, "a2t.wav"),
        "-i", os.path.join(D, "a3t.wav"),
        "-i", os.path.join(D, "a4t.wav"),
        "-filter_complex", filter_graph,
        "-map", "[vout]", "-map", "[aout]",
        "-t", "14.08",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart",
        os.path.join(D, "ep1_color.mp4")]

p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="ignore")
print("rc", p.returncode)
print(p.stderr[-1500:])
if os.path.exists(os.path.join(D, "ep1_color.mp4")):
    print("size", round(os.path.getsize(os.path.join(D, "ep1_color.mp4")) / 1048576, 2), "MB")
