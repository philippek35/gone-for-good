"""Join the recorded podcast parts into one file for the website and write the player's data.

Inputs (read only, never changed)
  podcast/audio/raw/part-NN.mp3   each part as downloaded from ElevenLabs
  podcast/script.md               through build_elevenlabs.py: the turns, their parts and sections

Outputs (rewritten on every run)
  static/podcast/companion.mp3    the recorded parts in order (part 1, 2, ... up to the first one
                                  missing): in each part, both voices brought to the same
                                  level; the whole raised by one gain to -18 LUFS, with a
                                  look-ahead limiter taking off the short peaks above -2 dBFS
                                  (no slow gain riding, so the voices stay level); mono MP3
  src/lib/data/podcast.json       chapters and turns with their start times, the audio's length and
                                  a small waveform; chapters not recorded yet have no times

How the turn times are found, so the transcript can follow the audio:
  1. each part is cut into stretches of speech at every pause (frames well below the part's speech
     level), and the pitch of each stretch is measured;
  2. the two voices lie about an octave apart (host ~210 Hz, analyst ~110 Hz): their typical pitch
     in the part is found by splitting the stretches into a higher and a lower group;
  3. each turn gets a run of consecutive stretches, in order, chosen so that as little speech as
     possible sits on the other voice's side of the pitch midpoint, each turn's length fits its
     share of the text, and turns start after longer pauses where there is a choice;
  4. each turn's pitch is measured again: the host's voice is the higher one. The script stops if a
     turn's pitch is on the wrong side, and prints every turn's start, length, speaking rate and
     pitch.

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
import time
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
SEG_GAP = 0.12  # seconds: a pause this long or longer ends a stretch of speech
MIN_GAP = 0.18  # seconds: an ordinary pause between turns (the scale of the pause bonus)
VOICES = (210.0, 112.0)  # Hz: first guesses of the host's and the analyst's typical pitch
MISMATCH = 1.0  # cost per second of speech per tenth of an octave on the other voice's side
FIT = 2.0  # cost of a turn's length against its share of the text: FIT * ln(actual / expected) ** 2
PAUSE = 0.5  # bonus for a turn that starts after a longer pause: PAUSE * ln(pause / MIN_GAP)
MARGIN = 0.3  # seconds of pause kept before and after each part
TARGET_I = -18.0  # LUFS: loudness of the joined file (podcast apps often use -16; reaching that
# would take about twice as much limiting of the analyst's sharp peaks, see normalise)
LIMIT = -2.0  # dBFS: ceiling of the peak limiter (true peaks land a little higher)
BITRATE = "96k"
BINS = 400  # waveform resolution
MAX_GAP = 12.0  # dB: a larger gap between the voices within a part would suggest wrong turn times (seen: 6 to 9 dB)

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


def segments(x: np.ndarray, db: np.ndarray, floor: float, s0: float, s1: float) -> list[tuple[float, float, float]]:
    """The speech between s0 and s1, cut at every pause of SEG_GAP or more: (start, end, pitch)."""
    gaps = [(a * HOP + HOP, b * HOP + HOP) for a, b in runs(db < floor)]
    gaps = [g for g in gaps if g[1] - g[0] >= SEG_GAP and g[0] > s0 and g[1] < s1]
    edges = [s0] + [t for g in gaps for t in g] + [s1]
    return [(a, b, pitch(x, a, b, db, floor)) for a, b in zip(edges[::2], edges[1::2])]


def voice_split(segs: list[tuple[float, float, float]]) -> tuple[float, float]:
    """Typical pitch (Hz) of the higher and the lower voice: two groups of stretches, by log pitch,
    each stretch counted by its length."""
    pts = [(math.log2(f), b - a) for a, b, f in segs if not math.isnan(f)]
    hi, lo = math.log2(VOICES[0]), math.log2(VOICES[1])
    for _ in range(20):
        mid = (hi + lo) / 2
        up = [(p, w) for p, w in pts if p >= mid]
        dn = [(p, w) for p, w in pts if p < mid]
        if not up or not dn:
            break
        hi = sum(p * w for p, w in up) / sum(w for _, w in up)
        lo = sum(p * w for p, w in dn) / sum(w for _, w in dn)
    return 2**hi, 2**lo


def align(segs: list[tuple[float, float, float]], whos: list[str], lengths: list[int], voices: tuple[float, float]) -> list[int]:
    """Give each turn a run of consecutive stretches, in order, at least one each, by least cost:
    speech on the other voice's side of the pitch midpoint, turn lengths off their share of the
    text, less a bonus for longer pauses before a turn. Returns each turn's first stretch."""
    n, k = len(segs), len(whos)
    if n < k:
        raise SystemExit(f"only {n} stretches of speech for {k} turns")
    mid = (math.log2(voices[0]) + math.log2(voices[1])) / 2
    per_char = (segs[-1][1] - segs[0][0]) / sum(lengths)
    wrong = {}  # running total of each voice's wrong-side cost over the stretches
    for who, sign in (("HOST", 1), ("ANALYST", -1)):
        run = [0.0]
        for a, b, f in segs:
            off = 0.0 if math.isnan(f) else max(0.0, sign * (mid - math.log2(f)))
            run.append(run[-1] + MISMATCH * (b - a) * off / 0.1)
        wrong[who] = run
    inf = math.inf
    best = [[inf] * (n + 1) for _ in range(k + 1)]  # best[t][j]: turns 1..t on stretches 0..j-1
    back = [[0] * (n + 1) for _ in range(k + 1)]
    best[0][0] = 0.0
    for t in range(1, k + 1):
        who, expect = whos[t - 1], max(0.5, lengths[t - 1] * per_char)
        for j in range(t, n - (k - t) + 1):
            for i in range(t - 1, j):  # turn t on stretches i..j-1
                if best[t - 1][i] == inf:
                    continue
                c = best[t - 1][i] + wrong[who][j] - wrong[who][i] + FIT * math.log((segs[j - 1][1] - segs[i][0]) / expect) ** 2
                if i > 0:
                    c -= PAUSE * math.log((segs[i][0] - segs[i - 1][1]) / MIN_GAP)
                if c < best[t][j]:
                    best[t][j], back[t][j] = c, i
    firsts, j = [], n
    for t in range(k, 0, -1):
        j = back[t][j]
        firsts.append(j)
    return firsts[::-1]


def turn_times(x: np.ndarray, ts: list[dict]) -> dict:
    """Where each turn of a part starts and ends in the part's audio x (seconds), and the part's
    speech span, frames, pause level and voices."""
    db = frame_db(x)
    floor = float(np.percentile(db, 95)) + SILENT_DB
    loud = np.flatnonzero(db >= floor)
    s0, s1 = loud[0] * HOP, (loud[-1] + 2) * HOP
    segs = segments(x, db, floor, s0, s1)
    voices = voice_split(segs)
    firsts = align(segs, [t["who"] for t in ts], [len(strip_tags(t["voiced"])) for t in ts], voices)
    starts = [segs[f][0] for f in firsts]
    ends = [segs[f - 1][1] for f in firsts[1:]] + [s1]
    return {"s0": s0, "s1": s1, "starts": starts, "ends": ends, "db": db, "floor": floor, "voices": voices}


def ebur128(ff: str, x: np.ndarray, peak: bool = False) -> tuple[float, float]:
    """Integrated loudness (LUFS) and, if asked, true peak (dBTP) of a mono signal (EBU R128)."""
    af = "ebur128=framelog=quiet" + (":peak=true" if peak else "")
    cmd = [ff, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", af, "-f", "null", "-"]
    err = subprocess.run(cmd, input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stderr.decode("utf-8", "replace")
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)[-1]) if peak else math.nan
    return i, tp


def lufs(ff: str, x: np.ndarray) -> float:
    return ebur128(ff, x)[0]


def normalise(ff: str, y: np.ndarray, out: Path) -> tuple[float, float, float]:
    """Raise y by one gain to TARGET_I and let a look-ahead limiter take off the peaks above LIMIT.
    ElevenLabs' analyst voice has short, sharp peaks about 26 dB above its loudness (the host's:
    about 19 dB), so a plain gain would stop some 10 dB short of the target. The limiter touches
    only those peaks (at -18 LUFS: about 5% of 10 ms frames, 1.3% by more than 3 dB; at -16 it
    would be 9% and 3%) and, unlike a loudness normaliser's dynamic mode, does not ride the gain,
    which would undo the levelling of the voices. Writes a mono MP3. Returns the MP3's loudness, its
    true peak, and the share of 10 ms frames the limiter turned down by more than 1 dB."""
    src = ["-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
    af = f"alimiter=limit={10 ** (LIMIT / 20):.4f}:attack=5:release=50:level=false:latency=true"
    gain = TARGET_I - ebur128(ff, y)[0]
    for _ in range(2):  # the limiter lowers the loudness a little: raise the gain by that, once
        raised = (y * 10 ** (gain / 20)).astype(np.float32)
        lim = np.frombuffer(subprocess.run([ff, "-v", "error", *src, "-af", af, "-f", "f32le", "-"], input=raised.tobytes(), capture_output=True, check=True).stdout, np.float32)
        if len(lim) != len(raised):
            raise SystemExit(f"limiter changed the length: {len(raised)} -> {len(lim)} samples")
        gain += TARGET_I - ebur128(ff, lim)[0]
    hop = int(HOP * RATE)
    n = len(lim) // hop
    pre = np.abs(raised[: n * hop]).reshape(n, hop).max(axis=1)
    post = np.abs(lim[: n * hop]).reshape(n, hop).max(axis=1)
    limited = float(np.mean(post < pre * 10 ** (-1 / 20)))
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ff, "-v", "error", "-y", *src, "-c:a", "libmp3lame", "-b:a", BITRATE, str(out)], input=lim.tobytes(), check=True)
    i, tp = ebur128(ff, decode(ff, out), peak=True)
    return i, tp, limited


def main() -> None:
    started = time.time()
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
            ts = plan[i - 1]
            tt = turn_times(x, ts)
            s0, s1, starts, ends, db, floor = tt["s0"], tt["s1"], tt["starts"], tt["ends"], tt["db"], tt["floor"]
            # cut the part to its speech with a margin; times below are in the joined file
            a, b = max(0.0, s0 - MARGIN), min(len(x) / RATE, s1 + MARGIN)
            piece = x[int(a * RATE) : int(b * RATE)]
            for t, st, en in zip(ts, starts, ends):
                t["start"] = round(offset + st - a - (0.12 if st > s0 else st - a), 2)
                t["f0"] = pitch(x, st, en, db, floor)
                t["secs"] = en - st
                spans.append((offset + st - a, offset + en - a, t["who"], i))
            pieces.append(piece)
            offset += len(piece) / RATE
            print(f"part {i}: voices at {tt['voices'][0]:.0f} and {tt['voices'][1]:.0f} Hz")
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

        # level the voices (EBU R128 loudness, as heard): ElevenLabs makes the analyst quieter than
        # the host, by a different amount in each part. In every part, the host's turns and the
        # analyst's turns are each brought to one level, midway between the two voices' overall
        # levels (the whole file is normalised afterwards, so only the balance matters).
        def level(sel: list[tuple[float, float, str, int]]) -> float:
            return lufs(ff, np.concatenate([y[int(s * RATE) : int(e * RATE)] for s, e, *_ in sel]))

        overall = {w: level([sp for sp in spans if sp[2] == w]) for w in ("HOST", "ANALYST") if any(sp[2] == w for sp in spans)}
        target = sum(overall.values()) / len(overall)
        gains: dict[tuple[int, str], float] = {}
        print(f"loudness while speaking (LUFS): host {overall.get('HOST', math.nan):.1f}, analyst {overall.get('ANALYST', math.nan):.1f}; each part's voices brought to {target:.1f}")
        for i in recorded:
            part_lu = {}
            for who in ("HOST", "ANALYST"):
                sel = [sp for sp in spans if sp[3] == i and sp[2] == who]
                if sel:
                    part_lu[who] = level(sel)
                    gains[(i, who)] = target - part_lu[who]
            gap = part_lu.get("HOST", math.nan) - part_lu.get("ANALYST", math.nan)
            if abs(gap) > MAX_GAP:
                raise SystemExit(f"part {i}: the voices differ by {gap:.1f} dB; more than {MAX_GAP} dB suggests wrong turn times")
            print(f"  part {i}: " + ", ".join(f"{w.lower()} {lu:.1f} ({target - lu:+.1f} dB)" for w, lu in part_lu.items()) + f"; gap {gap:.1f} dB")
        g = np.ones(len(y), np.float32)
        ramp = int(0.01 * RATE)
        for s, e, who, i in spans:
            k = 10 ** (gains[(i, who)] / 20)
            a, b = int(s * RATE), int(e * RATE)
            g[a:b] = k
            g[a : a + ramp] = np.linspace(1, k, ramp)[: len(g[a : a + ramp])]
            g[max(a, b - ramp) : b] = np.linspace(k, 1, ramp)[: len(g[max(a, b - ramp) : b])]
        y = y * g

        print(f"({time.time() - started:.0f} s) levelled; normalising")
        out_i, out_tp, limited = normalise(ff, y, OUT_AUDIO)
        print(f"whole file: {out_i:.1f} LUFS, true peak {out_tp:.1f} dBTP; limiter active (> 1 dB) in {100 * limited:.1f}% of 10 ms frames")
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
