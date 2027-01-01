"""Puts the general Tiberius icons and the Tiberius bell on the taskbar of older desktop pictures and films.
Only the icon part and the bell are replaced (taken from Store/pictures/18-desktop-clean.png); clock and the rest stay.
Use: python3 clean-taskbar.py <old picture or .mp4> <new file>    (1920 wide, taskbar at the bottom)"""
import os, subprocess, sys, tempfile
from PIL import Image
src, out = sys.argv[1:3]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
good = Image.open(root + "/Store/pictures/18-desktop-clean.png").convert("RGB"); h = good.height
ICONS, BELL = good.crop((66, h - 54, 800, h - 7)), good.crop((1492, h - 50, 1536, h - 11))
if src.endswith(".mp4"):
    with tempfile.TemporaryDirectory() as t:
        ICONS.save(t + "/a.png"); BELL.save(t + "/b.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", t + "/a.png", "-i", t + "/b.png", "-filter_complex", "[0][1]overlay=66:H-54[x];[x][2]overlay=1492:H-50,format=yuv420p",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-movflags", "+faststart", "-map_metadata", "-1", out], check=True)
else:
    im = Image.open(src).convert("RGB"); assert im.width == 1920; im.paste(ICONS, (66, im.height - 54)); im.paste(BELL, (1492, im.height - 50)); im.save(out, optimize=True)
