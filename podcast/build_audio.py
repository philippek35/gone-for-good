"""Join the recorded podcast parts into one file for the website and write the player's data.

Inputs (read only, never changed)
  podcast/audio/raw/part-NN.mp3   each part as downloaded from ElevenLabs
  podcast/script.md               through build_elevenlabs.py: the turns, their parts and sections

Outputs (rewritten on every run)
  static/podcast/companion.mp3    the recorded parts in order (part 1, 2, ... up to the first one
                                  missing): the analyst's turns brought to the host's level, the
                                  whole at -16 LUFS, mono MP3
  src/lib/data/podcast.json       chapters and turns with their start times, the audio's length and
                                  a small waveform; chapters not recorded yet have no times

How the turn times are found, so the transcript can follow the audio:
  1. the pauses in each part are measured (frames well below the part's speech level);
  2. a turn boundary is expected where the text before it would end at an even speaking rate; the
     pauses that fit these expected points best, in order, become the boundaries;
  3. each turn's pitch is measured: the host's voice is the higher one. The script stops if a turn's
     pitch is on the wrong side, and prints every turn's start, length, speaking rate and pitch.

A part may only be used once its text is frozen in build_elevenlabs.py (FROZEN), so the audio and
the transcript cannot drift apart.

Run from the website folder:
  python podcast/build_audio.py                 # uses ffmpeg from --ffmpeg, $FFMPEG, PATH or imageio-ffmpeg
  python podcast/build_audio.py --raw DIR       # other input folder; the result is marked as a test
Needs numpy (in .venv).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
sys.path.insert(0, str(HERE))
import build_elevenlabs as be  # noqa: E402

RAW = HERE / "audio" / "raw"
OUT_AUDIO = SITE / "static" / "podcast" / "companion.mp3"
OUT_DATA = SITE / "src" / "lib" / "data" / "podcast.json"

RATE = 44100
HOP = 0.01  # seconds between analysis frames (each frame is two hops long)
SILENT_DB = -32  # a frame this far below the part's speech level is a pause
MIN_GAP = 0.18  # seconds: the shortest pause that can separate two turns
SIGMA = 4.0  # seconds: how far a boundary may plausibly sit from its expected point
MARGIN = 0.3  # seconds of pause kept before and after each part
TARGET = "I=-16:TP=-1.5:LRA=11"  # loudness of the joined file (a common podcast level)
BITRATE = "96k"
BINS = 400  # waveform resolution
MAX_GAIN = 9.0  # dB: a larger gap would suggest misplaced turn boundaries (part 1: 6.3 dB)

# The page section each chapter talks about (ids in src/routes/+page.svelte); None: no link.
ANCHOR = {
    "Cold open": None,
    "The question": "in-brief",
    "Measuring the layoffs": "where",
    "A pattern is not a cause": "pattern",
    "How the authors isolate layoffs": "method",
    "The county results, re-run": "counties",
    "How stable the county result is": "robustness",
    "From places to people": "who",
    "The replication's main finding": "survey",
    "The extension": "extension",
    "What to take away": "limits",
    "Close": None,
}


def find_ffmpeg(arg: str | None) -> str:
    for c in (arg, os.environ.get("FFMPEG"), shutil.which("ffmpeg")):
        if c:
            return c
    try:
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise SystemExit("ffmpeg not found: pass --ffmpeg PATH, set FFMPEG, or pip install imageio-ffmpeg")


def decode(ff: str, path: Path) -> np.ndarray:
    cmd = [ff, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def frame_db(x: np.ndarray) -> np.ndarray:
    hop = int(HOP * RATE)
    win = 2 * hop
    n = max(0, (len(x) - win) // hop + 1)
    sq = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    starts = np.arange(n) * hop
    power = (sq[starts + win] - sq[starts]) / win
    return 10 * np.log10(power + 1e-12)


def runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """[start, end) of each run of True."""
    d = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def strip_tags(s: str) -> str:
    return re.sub(r"\[[^\]]+\]\s*", "", s)


def place_boundaries(cands: list[tuple[float, float]], expected: list[float]) -> list[int]:
    """Pick one pause per expected boundary, in order, by least cost (distance and pause length)."""
    k, m = len(expected), len(cands)
    if m < k:
        raise SystemExit(f"only {m} pauses for {k} turn boundaries")
    inf = math.inf
    cost = [[((c[0] + c[1]) / 2 - e) ** 2 / SIGMA**2 - math.log((c[1] - c[0]) / MIN_GAP) for c in cands] for e in expected]
    best = [[inf] * m for _ in range(k)]
    back = [[-1] * m for _ in range(k)]
    for j in range(m):
        best[0][j] = cost[0][j]
    for i in range(1, k):
        run_min, run_arg = inf, -1
        for j in range(m):
            if j > 0 and best[i - 1][j - 1] < run_min:
                run_min, run_arg = best[i - 1][j - 1], j - 1
            if run_arg >= 0:
                best[i][j] = cost[i][j] + run_min
                back[i][j] = run_arg
    j = min(range(m), key=lambda q: best[k - 1][q])
    out = [j]
    for i in range(k - 1, 0, -1):
        j = back[i][j]
        out.append(j)
    return out[::-1]


def pitch(x: np.ndarray, t0: float, t1: float, db: np.ndarray, floor: float) -> float:
    """Median pitch (Hz) of the loud frames between t0 and t1, by autocorrelation."""
    w = int(0.04 * RATE)
    lo, hi = int(RATE / 350), int(RATE / 70)
    win = np.hanning(w)
    vals = []
    frames = [f for f in range(int(t0 / HOP), min(int(t1 / HOP), len(db))) if db[f] > floor]
    for f in frames[::2]:
        a = int(f * HOP * RATE)
        seg = x[a : a + w]
        if len(seg) < w:
            continue
        seg = (seg - seg.mean()) * win
        spec = np.fft.rfft(seg, 2 * w)
        ac = np.fft.irfft(spec * np.conj(spec))[:w]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] > 0.3:
            vals.append(RATE / lag)
    return float(np.median(vals)) if len(vals) >= 5 else math.nan


def lufs(ff: str, x: np.ndarray) -> float:
    """Integrated loudness (EBU R128) of a mono signal."""
    cmd = [ff, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"]
    p = subprocess.run(cmd, input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", p.stderr.decode("utf-8", "replace"))[-1])


def loudnorm(ff: str, y: np.ndarray, out: Path) -> None:
    pcm = y.astype(np.float32).tobytes()
    src = ["-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
    p = subprocess.run([ff, "-hide_banner", *src, "-af", f"loudnorm={TARGET}:print_format=json", "-f", "null", "-"], input=pcm, capture_output=True, check=True)
    m = json.loads(re.findall(r"\{[^{}]+\}", p.stderr.decode("utf-8", "replace"))[-1])
    f = (
        f"loudnorm={TARGET}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ff, "-v", "error", "-y", *src, "-af", f, "-ar", str(RATE), "-ac", "1", "-c:a", "libmp3lame", "-b:a", BITRATE, str(out)], input=pcm, check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--ffmpeg")
    args = ap.parse_args()
    test = args.raw.resolve() != RAW.resolve()

    # the turns, their parts and sections, exactly as build_elevenlabs.py makes them
    turns = be.parse((HERE / "script.md").read_text(encoding="utf-8"))
    for t in turns:
        t["spoken"] = be.spoken(t["text"])
        t["voiced"] = t["spoken"]
    be.deliver(turns)
    plan = be.parts(turns)
    for i, p in enumerate(plan, 1):
        for t in p:
            t["part"] = i
            t["start"] = None

    # recorded parts: 1, 2, ... up to the first one missing
    recorded: list[int] = []
    for i, p in enumerate(plan, 1):
        if not (args.raw / f"part-{i:02d}.mp3").exists():
            break
        name = f"part-{i:02d}.txt"
        text = "\n\n".join(f"{be.SPEAKER[t['who']]}: {t['voiced']}" for t in p) + "\n"
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != be.FROZEN.get(name):
            raise SystemExit(f"{name}: audio exists but the text is not frozen in build_elevenlabs.py (FROZEN)")
        recorded.append(i)

    audio = None
    peaks: list[int] = []
    if recorded:
        ff = find_ffmpeg(args.ffmpeg)
        pieces, spans, offset = [], [], 0.0  # spans: (start, end, who) of each turn in the joined file
        print(f"{'turn':>4} {'part':>4} {'who':<7} {'start':>7} {'secs':>6} {'chars/s':>7} {'pitch':>6}")
        for i in recorded:
            x = decode(ff, args.raw / f"part-{i:02d}.mp3")
            db = frame_db(x)
            ref = float(np.percentile(db, 95))
            silent = db < ref + SILENT_DB
            loud = np.flatnonzero(~silent)
            s0, s1 = loud[0] * HOP, (loud[-1] + 2) * HOP  # speech span of the part
            cands = [(a * HOP + HOP, b * HOP + HOP) for a, b in runs(silent)]
            cands = [c for c in cands if c[1] - c[0] >= MIN_GAP and c[0] > s0 and c[1] < s1]
            ts = plan[i - 1]
            chars = np.cumsum([len(strip_tags(t["voiced"])) for t in ts])
            expected = [s0 + (s1 - s0) * c / chars[-1] for c in chars[:-1]]
            chosen = [cands[j] for j in place_boundaries(cands, expected)]
            starts = [s0] + [c[1] for c in chosen]
            ends = [c[0] for c in chosen] + [s1]
            # cut the part to its speech with a margin; times below are in the joined file
            a, b = max(0.0, s0 - MARGIN), min(len(x) / RATE, s1 + MARGIN)
            piece = x[int(a * RATE) : int(b * RATE)]
            for t, st, en in zip(ts, starts, ends):
                t["start"] = round(offset + st - a - (0.12 if st > s0 else st - a), 2)
                t["f0"] = pitch(x, st, en, db, ref + SILENT_DB)
                t["secs"] = en - st
                spans.append((offset + st - a, offset + en - a, t["who"]))
            pieces.append(piece)
            offset += len(piece) / RATE
            for n, t in enumerate(ts, 1):
                rate = len(strip_tags(t["voiced"])) / t["secs"]
                print(f"{n:>4} {i:>4} {t['who'].title():<7} {t['start']:>7.2f} {t['secs']:>6.1f} {rate:>7.1f} {t['f0']:>6.0f}")
        y = np.concatenate(pieces)

        # check the voices: every host turn above every analyst turn in pitch
        rec = [t for t in turns if t["start"] is not None]
        host = [t["f0"] for t in rec if t["who"] == "HOST" and not math.isnan(t["f0"])]
        ana = [t["f0"] for t in rec if t["who"] == "ANALYST" and not math.isnan(t["f0"])]
        if host and ana and min(host) <= max(ana):
            raise SystemExit("turn boundaries look wrong: a host turn is not higher in pitch than every analyst turn")
        rates = [len(strip_tags(t["voiced"])) / t["secs"] for t in rec]
        med = float(np.median(rates))
        odd = [n for n, r in enumerate(rates, 1) if abs(r / med - 1) > 0.45 and len(rec[n - 1]["voiced"]) > 40]
        if odd:
            print(f"check by ear: turns {odd} are much faster or slower than the rest")

        # level the voices: the analyst's turns to the host's loudness (EBU R128, as heard)
        def level(who: str) -> float:
            return lufs(ff, np.concatenate([y[int(s * RATE) : int(e * RATE)] for s, e, w in spans if w == who]))

        host_lufs = level("HOST")
        ana_lufs = level("ANALYST") if any(w == "ANALYST" for *_, w in spans) else host_lufs
        print(f"loudness while speaking: host {host_lufs:.1f} LUFS, analyst {ana_lufs:.1f} LUFS")
        gain = host_lufs - ana_lufs
        if abs(gain) > MAX_GAIN:
            raise SystemExit(f"voices differ by {gain:.1f} dB; refusing to level by more than {MAX_GAIN} dB")
        g = np.ones(len(y), np.float32)
        ramp = int(0.01 * RATE)
        for s, e, w in spans:
            if w == "ANALYST":
                a, b = int(s * RATE), int(e * RATE)
                g[a:b] = 10 ** (gain / 20)
                g[a : a + ramp] = np.linspace(1, 10 ** (gain / 20), ramp)[: len(g[a : a + ramp])]
                g[max(a, b - ramp) : b] = np.linspace(10 ** (gain / 20), 1, ramp)[: len(g[max(a, b - ramp) : b])]
        y = y * g
        print(f"analyst raised by {gain:+.1f} dB to the host's level")

        loudnorm(ff, y, OUT_AUDIO)
        n = len(y) // BINS
        rms = np.sqrt(np.mean(y[: n * BINS].reshape(BINS, n) ** 2, axis=1))
        peaks = [int(v) for v in np.clip(np.round(100 * rms / np.percentile(rms, 98)), 0, 100)]
        audio = {
            "src": "podcast/companion.mp3",
            "duration": round(len(y) / RATE, 2),
            "bytes": OUT_AUDIO.stat().st_size,
        }
        print(f"{OUT_AUDIO.relative_to(SITE)}: {audio['duration']:.1f} s, {audio['bytes'] / 1e6:.2f} MB")
    elif OUT_AUDIO.exists():
        OUT_AUDIO.unlink()  # a file from an earlier run would no longer match the data

    chapters, seen = [], {}
    for t in turns:
        if t["section"] not in seen:
            title = re.sub(r"^[0-9]+\. ", "", t["section"])
            seen[t["section"]] = len(chapters)
            chapters.append({"title": title, "anchor": ANCHOR[title], "start": t["start"]})
    words = sum(len(t["text"].split()) for t in turns)
    data = {
        "test": test,
        "voices": {"host": "Jessica", "analyst": "Brian"},
        "parts": {"recorded": len(recorded), "total": len(plan)},
        "planned_minutes": round(words / 155),
        "audio": audio,
        "peaks": peaks,
        "chapters": chapters,
        "turns": [{"who": t["who"].title(), "chapter": seen[t["section"]], "start": t["start"], "text": t["text"]} for t in turns],
    }
    OUT_DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{OUT_DATA.relative_to(SITE)}: {len(chapters)} chapters, {len(turns)} turns, parts recorded: {recorded or 'none'}{' (TEST AUDIO)' if test else ''}")


if __name__ == "__main__":
    main()
