#!/usr/bin/env python3
"""Render client-journey transcripts to spoken audio via Gemini TTS.

Reads speaker-labelled transcripts (.docx from write_docx.py, or the markdown
they were rendered from), assigns one prebuilt voice per speaker, requests each
chunk with Gemini's multi-speaker speech config, and writes one MP3 per
transcript (WAV fallback when ffmpeg is absent).

Standard library only; the API is called with urllib. ffmpeg is the single
optional external tool, used purely for MP3 encoding.

Usage:
    python3 tts_audio.py <journey_dir | transcript.docx | transcript.md> ...
    python3 tts_audio.py <dir> --voices "Ruth=Kore,Steve=Puck"
    python3 tts_audio.py --selftest
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
import zipfile
from pathlib import Path

MODEL = "gemini-2.5-flash-preview-tts"
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
SAMPLE_RATE = 24000  # Gemini TTS returns 16-bit mono PCM at 24 kHz
CHUNK_CHARS = 3500
MAX_SPEAKERS = 2  # Gemini multi-speaker TTS limit

FEMALE_VOICES = ["Kore", "Aoede", "Leda", "Zephyr"]
MALE_VOICES = ["Puck", "Charon", "Fenrir", "Orus"]
KNOWN_F = {"Ruth", "Alison", "Hannah", "Jane", "Sarah", "Emma", "Claire",
           "Susan", "Karen", "Linda", "Carol", "Diane", "Janet", "Angela",
           "Pauline", "Sandra", "Valerie", "Wendy", "Gillian", "Marion", "Joan"}
KNOWN_M = {"Steve", "Stephen", "Paul", "John", "David", "Gordon", "Alan",
           "Brian", "Colin", "Derek", "Keith", "Martin", "Neil", "Philip",
           "Roger", "Trevor", "Graham", "Ian", "Barry", "Gareth", "Tom"}

TURN = re.compile(r"^([A-Z][\w'-]+):\s+(.*)$")
SKIP = re.compile(r"^(Date|Participants|Duration):|^\[\d\d:\d\d:\d\d\]$|^#")


def docx_paragraphs(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    paras = []
    for pm in re.finditer(r"<w:p[ >].*?</w:p>", xml, re.S):
        text = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", pm.group(0)))
        paras.append(text)
    return paras


def parse_turns(path: Path) -> list[tuple[str, str]]:
    """(speaker, text) pairs from a transcript docx or markdown file."""
    if path.suffix.lower() == ".docx":
        lines = docx_paragraphs(path)
    else:
        lines = [re.sub(r"\*\*", "", l) for l in path.read_text().splitlines()]
    turns = []
    for line in lines:
        line = line.strip()
        if not line or SKIP.search(line):
            continue
        m = TURN.match(line)
        if m:
            turns.append((m.group(1), m.group(2)))
        elif turns:
            turns[-1] = (turns[-1][0], turns[-1][1] + " " + line)
    return turns


def chunk_turns(turns: list[tuple[str, str]], limit: int = CHUNK_CHARS) -> list[str]:
    chunks, cur, size = [], [], 0
    for speaker, text in turns:
        line = f"{speaker}: {text}"
        if cur and size + len(line) > limit:
            chunks.append("\n".join(cur))
            cur, size = [], 0
        cur.append(line)
        size += len(line) + 1
    if cur:
        chunks.append("\n".join(cur))
    return chunks


def assign_voices(turns: list[tuple[str, str]],
                  overrides: dict[str, str]) -> dict[str, str]:
    speakers = list(dict.fromkeys(s for s, _ in turns))
    if len(speakers) > MAX_SPEAKERS:
        print(f"warning: {len(speakers)} speakers, TTS supports {MAX_SPEAKERS}; "
              f"extras use the second voice", file=sys.stderr)
    voices: dict[str, str] = {}
    f_i = m_i = 0
    for i, s in enumerate(speakers[:MAX_SPEAKERS]):
        if s in overrides:
            voices[s] = overrides[s]
        elif s in KNOWN_F:
            voices[s] = FEMALE_VOICES[f_i % len(FEMALE_VOICES)]; f_i += 1
        elif s in KNOWN_M:
            voices[s] = MALE_VOICES[m_i % len(MALE_VOICES)]; m_i += 1
        else:
            voices[s] = (FEMALE_VOICES + MALE_VOICES)[i]
    for s in speakers[MAX_SPEAKERS:]:
        voices[s] = voices[speakers[1]] if len(speakers) > 1 else voices[speakers[0]]
    return voices


def tts_request(chunk: str, voices: dict[str, str], api_key: str,
                model: str) -> bytes:
    two = list(dict.fromkeys(voices.items()))[:MAX_SPEAKERS]
    body = {
        "contents": [{"parts": [{"text":
            "Read this meeting conversation aloud, naturally, at a normal "
            "conversational pace:\n\n" + chunk}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
                {"speaker": s,
                 "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}
                for s, v in two
            ]}},
        },
    }
    req = urllib.request.Request(
        API.format(model=model) + f"?key={api_key}",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.load(resp)
            part = data["candidates"][0]["content"]["parts"][0]
            return base64.b64decode(part["inlineData"]["data"])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 4:
                wait = 2 ** (attempt + 2)
                print(f"  HTTP {e.code}, retrying in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            detail = e.read().decode(errors="replace")[:300]
            sys.exit(f"error: TTS request failed ({e.code}): {detail}")
        except (KeyError, IndexError):
            sys.exit("error: unexpected TTS response shape (no audio part)")
    raise RuntimeError("unreachable")


def write_audio(pcm: bytes, out_base: Path) -> Path:
    if shutil.which("ffmpeg"):
        out = out_base.with_suffix(".mp3")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le",
             "-ar", str(SAMPLE_RATE), "-ac", "1", "-i", "-",
             "-b:a", "64k", str(out)],
            input=pcm, check=True,
        )
        return out
    out = out_base.with_suffix(".wav")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm)
    print("note: ffmpeg not found, wrote WAV instead of MP3", file=sys.stderr)
    return out


def render_file(path: Path, api_key: str, model: str,
                overrides: dict[str, str]) -> None:
    turns = parse_turns(path)
    if not turns:
        print(f"skip {path.name}: no speaker turns found")
        return
    voices = assign_voices(turns, overrides)
    chunks = chunk_turns(turns)
    print(f"{path.name}: {len(turns)} turns, {len(chunks)} chunk(s), "
          f"voices {voices}")
    pcm = b""
    for i, chunk in enumerate(chunks, 1):
        print(f"  chunk {i}/{len(chunks)}")
        pcm += tts_request(chunk, voices, api_key, model)
        if i < len(chunks):
            time.sleep(2)  # stay under TTS rate limits
    out = write_audio(pcm, path.with_suffix(""))
    secs = len(pcm) / (SAMPLE_RATE * 2)
    print(f"  wrote {out.name} ({secs/60:.1f} min)")


def _selftest() -> None:
    turns = [("Ruth", "Hello there."), ("Steve", "Morning." )] * 200
    chunks = chunk_turns(turns, limit=200)
    assert all(len(c) <= 220 for c in chunks) and sum(
        c.count("\n") + 1 for c in chunks) == 400
    v = assign_voices([("Ruth", "x"), ("Steve", "y")], {})
    assert v["Ruth"] in FEMALE_VOICES and v["Steve"] in MALE_VOICES
    v = assign_voices([("A", "x"), ("B", "y"), ("C", "z")], {"A": "Kore"})
    assert v["A"] == "Kore" and v["C"] == v["B"]
    print("selftest ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inputs", nargs="*", help="journey dir(s) or transcript file(s)")
    ap.add_argument("--api-key", help="Gemini API key (default: $GEMINI_API_KEY / $GOOGLE_API_KEY)")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--voices", default="",
                    help='per-speaker overrides, e.g. "Ruth=Kore,Steve=Puck"')
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        _selftest()
        return
    if not args.inputs:
        ap.error("provide a journey directory or transcript file (or --selftest)")

    api_key = args.api_key or os.environ.get("GEMINI_API_KEY") \
        or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        sys.exit("error: no API key. Set GEMINI_API_KEY (or GOOGLE_API_KEY) "
                 "or pass --api-key. If you are an agent: ask the user for "
                 "the key; do not go looking for it.")

    overrides = dict(p.split("=", 1) for p in args.voices.split(",") if "=" in p)
    files: list[Path] = []
    for inp in args.inputs:
        p = Path(inp).expanduser()
        if p.is_dir():
            files += sorted(p.glob("*.docx"))
        elif p.exists():
            files.append(p)
        else:
            sys.exit(f"error: {p} does not exist")
    if not files:
        sys.exit("error: no transcripts found")
    for f in files:
        render_file(f, api_key, args.model, overrides)


if __name__ == "__main__":
    main()
