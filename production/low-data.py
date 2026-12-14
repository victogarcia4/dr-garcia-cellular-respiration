"""Build the low-data web variants after production/package.py."""
from pathlib import Path
import subprocess

media = Path(__file__).resolve().parents[1] / "app" / "media"
source = media / "respiration.mp4"

def encode(output, *opts):
    subprocess.run(["ffmpeg", "-y", "-i", str(source), *opts,
                    "-movflags", "+faststart", str(media / output)], check=True)
encode("respiration-low-data.mp4", "-vf", "fps=24", "-c:v", "libx264",
       "-threads", "4", "-preset", "veryfast", "-crf", "24", "-maxrate", "950k",
       "-bufsize", "1900k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "80k")
encode("respiration-narration.m4a", "-vn", "-c:a", "aac", "-ac", "1", "-b:a", "64k")
