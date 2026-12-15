# -*- coding: utf-8 -*-
"""qa_compare.py - measure a finished Short against the style benchmark (STYLE-BIBLE.md).
python -I tools/qa_compare.py <our.mp4> [--ref ref1.mp4 ref2.mp4 ...] [--out DIR]
Prints one table (duration, sec/cut, longest shot, LUFS, LRA, true peak, stereo side level) + PASS/FAIL per gate,
and writes <out>/sheet_<name>.jpg contact sheets (1 frame / 2 s) to compare by eye. Needs ffmpeg/ffprobe on PATH."""
import os, re, subprocess, sys

GATES = {                                  # from STYLE-BIBLE.md (measured on the winners, 2026-12-15)
    "sec_per_cut_max": 3.0,                # winners 2.2-3.7; ours ep19 4.6
    "longest_shot_max": 6.0,               # winners' longest 5.9 (polar bear)
    "lufs_min": -15.0, "lufs_max": -13.0,  # winners -14.0..-14.2
    "true_peak_max": -1.0,
    "side_db_min": -60.0,                  # stereo: side channel above -60 dB (mono = -80 or lower)
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def measure(path, out):
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip())
    cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)",
            run(["ffmpeg", "-nostats", "-i", path, "-vf", "select='gt(scene,0.25)',showinfo", "-an", "-f", "null", "-"]).stderr)]
    edges = [0.0] + cuts + [dur]
    shots = [b - a for a, b in zip(edges, edges[1:])]
    e = run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"]).stderr
    summ = e[e.rfind("Summary:"):]
    num = lambda k: float(re.search(k + r":\s+(-?[0-9.]+|-inf)", summ).group(1).replace("-inf", "-200"))
    side = run(["ffmpeg", "-nostats", "-i", path, "-af", "pan=mono|c0=0.5*c0-0.5*c1,astats=metadata=0", "-f", "null", "-"]).stderr
    s = re.findall(r"RMS level dB:\s+(-?[0-9.]+|-inf)", side)
    side_db = float(s[-1].replace("-inf", "-200")) if s else -200.0
    name = os.path.splitext(os.path.basename(path))[0]
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", "fps=1/2,scale=216:-1,tile=10x2", "-frames:v", "1",
         os.path.join(out, "sheet_%s.jpg" % name)])
    return dict(name=name, dur=dur, spc=dur / len(shots), longest=max(shots), lufs=num("I"), lra=num("LRA"), tp=num("Peak"), side=side_db)


def gates(m):
    g = GATES
    return {
        "cuts": m["spc"] <= g["sec_per_cut_max"],
        "longest": m["longest"] <= g["longest_shot_max"],
        "loud": g["lufs_min"] <= m["lufs"] <= g["lufs_max"],
        "peak": m["tp"] <= g["true_peak_max"],
        "stereo": m["side"] >= g["side_db_min"],
    }


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    out = a[a.index("--out") + 1] if "--out" in a else os.path.dirname(os.path.abspath(a[0]))
    refs = []
    if "--ref" in a:
        for r in a[a.index("--ref") + 1:]:
            if r.startswith("--"):
                break
            refs.append(r)
    os.makedirs(out, exist_ok=True)
    print("%-22s %6s %7s %7s %7s %5s %6s %7s  %s" % ("file", "dur", "sec/cut", "longest", "LUFS", "LRA", "TP", "side", "gates"))
    ok_all = True
    for i, p in enumerate([a[0]] + refs):
        m = measure(p, out)
        res = gates(m)
        if i == 0:
            ok_all = all(res.values())
        print("%-22s %6.1f %7.1f %7.1f %7.1f %5.1f %6.1f %7.1f  %s" % (m["name"][:22], m["dur"], m["spc"], m["longest"], m["lufs"], m["lra"], m["tp"], m["side"],
              " ".join(("%s:%s" % (k, "ok" if v else "FAIL")) for k, v in res.items()) + ("" if i == 0 else "  (ref)")))
    print("RESULT:", "PASS" if ok_all else "FAIL", "| sheets in", out)
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
