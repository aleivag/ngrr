"""Measure an ngrr executable: size, first-run and repeat startup, and a real build.

    python packaging/bench.py dist/ngrr [label] [--json out.json]
"""
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def timed(cmd, cwd) -> float:
    t = time.perf_counter()
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)
    return time.perf_counter() - t


def main():
    args = sys.argv[1:]
    out_json = None
    if "--json" in args:
        i = args.index("--json")
        out_json = args[i + 1]
        del args[i:i + 2]
    exe = [str(Path(a).resolve()) if Path(a).is_file() else a for a in args[0].split()]
    label = args[1] if len(args) > 1 else args[0]
    sheet = str(ROOT / "examples" / "pink-floyd-shine-on-you-crazy-diamond.toml")
    with tempfile.TemporaryDirectory() as tmp:
        first = timed(exe + ["--version"], tmp)                     # includes unpacking for onefile tools
        repeat = statistics.median(timed(exe + ["--version"], tmp) for _ in range(5))
        build = statistics.median(timed(exe + ["build", sheet, "-o", tmp], tmp) for _ in range(3))
    path = Path(exe[-1]) if len(exe) > 1 else Path(exe[0])
    res = {"label": label, "os": sys.platform, "size_mb": round(path.stat().st_size / 1e6, 2),
           "first_run_s": round(first, 2), "repeat_run_s": round(repeat, 2), "build_3_presets_s": round(build, 2)}
    print(json.dumps(res))
    if out_json:
        Path(out_json).write_text(json.dumps(res))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as fh:
            fh.write(f"| {label} | {sys.platform} | {res['size_mb']} MB | {res['first_run_s']} s | "
                     f"{res['repeat_run_s']} s | {res['build_3_presets_s']} s |\n")


if __name__ == "__main__":
    main()
