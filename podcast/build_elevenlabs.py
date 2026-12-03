"""Build the ElevenLabs version of the podcast from script.md.

What it does, so the audio text cannot drift from the checked script:
  1. reads the HOST / ANALYST turns of script.md and drops the claim numbers [n];
  2. writes every number in words, from the explicit table NUMBERS (fails if a digit is left);
  3. adds delivery tags and a few hesitations from the explicit table DELIVERY (each must
     match exactly one turn, once);
  4. cuts the dialogue into parts of at most LIMIT characters of spoken text (the Text to
     Dialogue API takes 2,000 per request), at section breaks where possible.

Outputs, all rewritten on every run:
  elevenlabs/part-NN.txt   one file per request, "Speaker 1:" = host, "Speaker 2:" = analyst
  elevenlabs/parts.json    the same parts as Text to Dialogue "inputs" (voice ids are placeholders)
  transcript.txt           plain transcript for the website (numbers as digits, no tags)

Run from the website folder:  python podcast/build_elevenlabs.py
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 1950  # characters of spoken text per request; the API limit is 2,000

# Longest matches first. Spoken forms chosen for a listener, not a reader.
NUMBERS: list[tuple[str, str]] = [
    ("448 of 465", "four hundred and forty-eight of four hundred and sixty-five"),
    ("63,600", "sixty-three thousand six hundred"),
    ("minus 0.234", "minus zero point two three four"),
    ("minus 0.145", "minus zero point one four five"),
    ("minus 0.102", "minus zero point one oh two"),
    ("minus 0.018", "minus zero point oh one eight"),
    ("minus 0.60", "minus zero point six"),
    ("minus 0.51", "minus zero point five one"),
    ("minus 0.05", "minus zero point oh five"),
    ("plus 0.185", "plus zero point one eight five"),
    ("plus 0.51", "plus zero point five one"),
    ("0.281", "zero point two eight one"),
    ("0.257", "zero point two five seven"),
    ("0.046", "zero point oh four six"),
    ("0.068", "zero point oh six eight"),
    ("about 234", "about two hundred and thirty-four"),
    ("below 10", "below ten"),
    ("about 6.3", "about six point three"),
    ("by 5.3 points", "by five point three points"),
    ("by 8 points", "by eight points"),
    ("A value of 6 means", "A value of six means"),
    ("38 percent", "thirty-eight percent"),
    ('"roughly 25%"', '"roughly twenty-five percent"'),
    ("47 extra terms", "forty-seven extra terms"),
    ("95 percent", "ninety-five percent"),
    ("2021", "twenty twenty-one"),
    ("2016", "twenty sixteen"),
    ("2015", "twenty fifteen"),
    ("2012", "twenty twelve"),
    ("2011", "twenty eleven"),
    ("2008", "two thousand eight"),
    ("p-value", "p value"),
    ("white–non-white gap", "white versus non-white gap"),
]

# (turn, old, new). `turn` picks one turn: "=text" must equal the whole turn, otherwise it must
# be a substring of exactly one turn. `old` must occur once in that turn. Tags describe the
# voice only (ElevenLabs v4 audio tags); hesitations are ellipses, "um", "uh".
DELIVERY: list[tuple[str, str, str]] = [
    ("the American counties that had lost", "In twenty sixteen", "[thoughtful] In twenty sixteen"),
    ("One part held up less well", "One part held up", "One part... held up"),
    ("This is the audio companion", "This is the audio companion", "[warmly] This is the audio companion"),
    ("And the charts we talk about", "And the charts", "[warmly] And the charts"),
    ("So, the paper. Who wrote it", "So, the paper.", "[curious] So, the paper."),
    ("this is the interesting part", "And, this is the interesting part", "And, um, this is the interesting part"),
    ("=Different how?", "Different how?", "[curious] Different how?"),
    ("How do you even measure", "How do you even measure", "[curious] Hm. How do you even measure"),
    ("With a count. Take", "With a count.", "[matter-of-fact] With a count."),
    ("Here's the raw picture.", "Here's the raw picture.", "So, here's the raw picture."),
    ("=Case closed, then?", "Case closed, then?", "[half-joking] Case closed, then?"),
    ("really the heart of the paper", "No. And that's really", "[laughs softly] No. And that's, uh, really"),
    ("It needs two things.", "It needs two things.", "Well, it needs two things."),
    ("It needs two things.", "That can't be tested.", "That... can't be tested."),
    ("=Opposite signs.", "Opposite signs.", "[intrigued] Opposite signs."),
    ("Small, but it's the kind of thing", "Small, but", "[gently] Small, but"),
    ("Right, and that trap has a name", "Right, and that trap", "Right. And that trap"),
    ("=Is that significant?", "Is that significant?", "[curious] Is that significant?"),
    ("That's where it gets interesting.", "Well. That's where", "Well... that's where"),
    ("=Go on.", "Go on.", "[intrigued] Go on."),
    ("=But?", "But?", "[curious] But?"),
    ("It matters right at the line", "It matters right", "[emphatic] It matters right"),
    ("So the main survey result goes from", "So the main survey", "[surprised] So the main survey"),
    ("=So what happened?", "So what happened?", "So... what happened?"),
    ("The group doesn't know, and doesn't guess.", "The group doesn't know", "[sighs] The group doesn't know"),
    ("And the group didn't stop there.", "And the group", "[curious] And the group"),
    ("the estimate could be picking up", "...the estimate", "[jumping in] ...the estimate"),
    ("=And?", "And?", "[expectant] And?"),
    ("The estimate falls from", "to minus zero point oh five", "to... minus zero point oh five"),
    ("So layoffs had no effect after all?", "So layoffs", "[skeptical] So layoffs"),
    ("No, and it's important not to jump there.", "No, and it's", "[firmly] No, and it's"),
    ("Let's zoom out.", "Let's zoom out.", "[warmly] Okay, let's zoom out."),
    ("What they did to American politics", "What they did", "[thoughtful] What they did"),
    ("The charts, every number", "The charts", "[warmly] The charts"),
]

# Parts already voiced in ElevenLabs: their text must not change, or audio and transcript would
# differ. sha256 of the part file as it was generated.
FROZEN = {
    "part-01.txt": "82953ce627d7bdba63585fc53b67a328e5ee7c57dc709df6495f8f43b2395981",  # voiced 3 Dec 2026
    "part-02.txt": "ce59f2ee1e47eb033d701897bf2647ba2a78741d3c72e432d4b548bdce794af1",  # voiced 3 Dec 2026
    "part-03.txt": "60ed915bd54f664e6fe1859cc6921f6a2e62c55758b2e122398cee47043833bf",  # voiced 3 Dec 2026
    "part-04.txt": "6fc80db6de2e8ccd973ab0ba273f6991e87c66a36444437f36e1fc3b0f65c4d3",  # voiced 3 Dec 2026
    "part-05.txt": "7ad7161a8f2e0375cad1a0d50ed18cfa2336044c23e88169e44f51eb0b113901",  # voiced 3 Dec 2026
    "part-06.txt": "4d172044aaff2ef41b94309b51a8b58a0ef326e6859ea56ab61acf7836e37aad",  # voiced 3 Dec 2026
    "part-07.txt": "c9c4ce033c3a979c324e47d79d8c0c86f1c48c184c4dd7ecbf3aa11e88fff482",  # voiced 3 Dec 2026
}

SPEAKER = {"HOST": "Speaker 1", "ANALYST": "Speaker 2"}
VOICE = {"HOST": "HOST_VOICE_ID", "ANALYST": "ANALYST_VOICE_ID"}


def parse(md: str) -> list[dict]:
    """Turns of the script with the section they belong to."""
    body = md.split("\n---\n", 1)[1]
    turns: list[dict] = []
    section = ""
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("## "):
            section = line[3:]
        m = re.match(r"^(HOST|ANALYST): (.+)$", line)
        if m:
            text = re.sub(r"\s*\[\d+(?:, \d+)*\]", "", m.group(2)).strip()
            turns.append({"who": m.group(1), "section": section, "text": text})
    return turns


def spoken(text: str) -> str:
    for old, new in NUMBERS:
        text = text.replace(old, new)
    left = re.findall(r"\S*\d\S*", text)
    if left:
        raise SystemExit(f"Number left in spoken text: {left} in: {text[:80]}")
    return text


def deliver(turns: list[dict]) -> None:
    for anchor, old, new in DELIVERY:
        if anchor.startswith("="):
            hits = [t for t in turns if t["spoken"] == spoken(anchor[1:]) or t["text"] == anchor[1:]]
        else:
            hits = [t for t in turns if anchor in t["text"] or anchor in t["spoken"]]
        if len(hits) != 1:
            raise SystemExit(f"Delivery anchor {anchor!r} matches {len(hits)} turns")
        t = hits[0]
        if t["voiced"].count(old) != 1:
            raise SystemExit(f"Delivery text {old!r} occurs {t['voiced'].count(old)} times in {anchor!r}")
        t["voiced"] = t["voiced"].replace(old, new)


def parts(turns: list[dict]) -> list[list[dict]]:
    """Whole sections while they fit; a section that is too long is split at turns."""
    sections: list[list[dict]] = []
    for t in turns:
        if not sections or sections[-1][0]["section"] != t["section"]:
            sections.append([])
        sections[-1].append(t)
    out: list[list[dict]] = [[]]
    size = lambda p: sum(len(t["voiced"]) for t in p)
    for sec in sections:
        if size(out[-1]) + size(sec) <= LIMIT:
            out[-1].extend(sec)
            continue
        if out[-1]:
            out.append([])
        for t in sec:
            if size(out[-1]) + len(t["voiced"]) > LIMIT:
                out.append([])
            out[-1].append(t)
    return [p for p in out if p]


def main() -> None:
    md = (HERE / "script.md").read_text(encoding="utf-8")
    turns = parse(md)
    for t in turns:
        t["spoken"] = spoken(t["text"])
        t["voiced"] = t["spoken"]
    deliver(turns)

    outdir = HERE / "elevenlabs"
    outdir.mkdir(exist_ok=True)
    plan = parts(turns)
    texts = {
        f"part-{i:02d}.txt": "\n\n".join(f"{SPEAKER[t['who']]}: {t['voiced']}" for t in p) + "\n"
        for i, p in enumerate(plan, 1)
    }
    # a part that has already been voiced must keep its exact text; checked before writing anything
    for name, digest in FROZEN.items():
        if hashlib.sha256(texts.get(name, "").encode("utf-8")).hexdigest() != digest:
            raise SystemExit(f"{name} has already been voiced and its text would change; nothing written")
    for old in outdir.glob("part-*.txt"):
        old.unlink()
    manifest = []
    for i, p in enumerate(plan, 1):
        name = f"part-{i:02d}.txt"
        (outdir / name).write_text(texts[name], encoding="utf-8", newline="\n")
        chars = sum(len(t["voiced"]) for t in p)
        manifest.append(
            {
                "file": name,
                "sections": sorted({t["section"] for t in p}, key=[t["section"] for t in turns].index),
                "characters": chars,
                "inputs": [{"text": t["voiced"], "voice_id": VOICE[t["who"]]} for t in p],
            }
        )
    (outdir / "parts.json").write_text(
        json.dumps({"model": "Eleven v4 (look up the exact model_id in the API reference)", "parts": manifest}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    plain, section = [], None
    for t in turns:
        if t["section"] != section:
            section = t["section"]
            title = re.sub(r"^[0-9]+\. ", "", section)
            plain.append(f"\n{title}\n")
        plain.append(f"{t['who'].title()}: {t['text']}")
    (HERE / "transcript.txt").write_text("\n".join(plain).strip() + "\n", encoding="utf-8", newline="\n")

    words = sum(len(t["text"].split()) for t in turns)
    total = sum(m["characters"] for m in manifest)
    print(f"{len(turns)} turns, {words} words (~{words / 155:.1f} min at 155 words a minute)")
    print(f"{len(manifest)} parts, {total} characters in all")
    print(f"still to voice: {sum(m['characters'] for m in manifest if m['file'] not in FROZEN)} characters")
    for m in manifest:
        print(f"  {m['file']}: {m['characters']:>5} characters  {' / '.join(m['sections'])}")


if __name__ == "__main__":
    main()
