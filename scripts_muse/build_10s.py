#!/usr/bin/env python3
import pathlib, subprocess, sys
ROOT = pathlib.Path.home() / "workspace" / "tutu-english"
WORK = ROOT / "work_red_apple"
GEN = pathlib.Path.home() / "workspace/video-projects/d2aad344-2e84-5ccf-b14a-2e21c6822fab/red-apple-10s-silent.mp4"
ORIG = ROOT / "成片" / "兔兔_认识颜色_红苹果_What color Red_中英字幕.mp4"
OUT = ROOT / "成片" / "兔兔_认识颜色_红苹果_What color Red_中英字幕_10秒生成版.mp4"
subs = WORK / "subs"
filters = [
    "[0:v]scale=1920:1080:flags=lanczos,fps=30,setsar=1,format=yuv420p[base]",
    "[6:v]scale=232:121:flags=lanczos,format=rgba,fade=t=in:st=0.40:d=0.40:alpha=1[lg]",
    "[base][2:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,0.50,2.60)'[o1]",
    "[o1][3:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,2.65,3.90)'[o2]",
    "[o2][4:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,3.95,6.90)'[o3]",
    "[o3][5:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,6.95,9.98)'[o4]",
    "[o4][lg]overlay=x=67:y=49:enable='gte(t,0.40)'[vout]",
    # original child voice, pauses compressed, speech speed unchanged
    "[1:a]asplit=4[a1][a2][a3][a4]",
    "[a1]atrim=start=0.80:end=2.28,asetpts=PTS-STARTPTS,adelay=600|600[s1]",
    "[a2]atrim=start=4.20:end=4.82,asetpts=PTS-STARTPTS,adelay=2700|2700[s2]",
    "[a3]atrim=start=6.00:end=7.68,asetpts=PTS-STARTPTS,adelay=4000|4000[s3]",
    "[a4]atrim=start=10.00:end=11.10,asetpts=PTS-STARTPTS,adelay=7000|7000[s4]",
    "anullsrc=r=44100:cl=stereo,atrim=0:10[sil]",
    "[sil][s1][s2][s3][s4]amix=inputs=5:duration=first:dropout_transition=0:normalize=0[aout]",
]
args = ["ffmpeg", "-y", "-v", "error",
        "-i", str(GEN), "-i", str(ORIG),
        "-loop", "1", "-framerate", "30", "-t", "10", "-i", str(subs / "s1.png"),
        "-loop", "1", "-framerate", "30", "-t", "10", "-i", str(subs / "s2.png"),
        "-loop", "1", "-framerate", "30", "-t", "10", "-i", str(subs / "s3.png"),
        "-loop", "1", "-framerate", "30", "-t", "10", "-i", str(subs / "s4.png"),
        "-loop", "1", "-framerate", "30", "-t", "10", "-i", str(ROOT / "scripts" / "logo.png"),
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]", "-t", "10.00",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(OUT)]
p = subprocess.run(args)
print("rc", p.returncode)
if OUT.exists():
    print(OUT, OUT.stat().st_size, round(OUT.stat().st_size/1048576, 2), "MiB")
sys.exit(p.returncode)
