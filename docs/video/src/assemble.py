"""Join segments with xfade transitions -> codebots_mbot.mp4"""
import subprocess, json, sys
order = ["orig_intro", "orig_mokome", "new_hero", "new_specs", "new_explode", "new_pcb", "orig_surenkame", "new_bodies",
         "new_roverx", "new_arm", "orig_steps", "orig_programa", "new_app", "new_levels", "new_ideas", "new_numbers", "orig_outro"]
trans = ["fade", "smoothleft", "smoothup", "fade", "circleopen", "smoothleft", "fade", "smoothup",
         "smoothleft", "fade", "fade", "smoothleft", "smoothup", "smoothleft", "fade", "fadeblack"]
T = 0.7
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
files = [f"seg/{n}.mp4" for n in order]
D = [dur(f) for f in files]
inp = sum([["-i", f] for f in files], [])
fc, last, off = [], "[0:v]", 0.0
for i in range(1, len(files)):
    off += D[i - 1] - T
    out = f"[x{i}]" if i < len(files) - 1 else "[outv]"
    fc.append(f"{last}[{i}:v]xfade=transition={trans[i-1]}:duration={T}:offset={off:.3f}{out}")
    last = out
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[outv]", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-r", "30", sys.argv[1]], check=True)
print("total", round(sum(D) - T * (len(D) - 1), 1), "s")
