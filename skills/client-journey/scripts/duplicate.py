#!/usr/bin/env python3
"""Clone a generated client-journey directory under a new identity.

Copies the directory, invents (or accepts) a new household, then rewrites names
and identifiers in seed.md and inside every .docx — NI number, phone, email,
address, postcode, and every plan / policy / member reference, each replaced
with a fresh token of the same shape. Money figures, dates and dialogue are
left untouched, so two copies read as different clients with identical
finances.

Standard library only. A .docx is a zip of XML; text is patched in
word/document.xml without re-rendering, so formatting survives byte-for-byte.

Usage:
    python3 duplicate.py <journey_dir>
    python3 duplicate.py <journey_dir> --surname Bloggs
    python3 duplicate.py <journey_dir> --out-dir ~/Desktop
    python3 duplicate.py --selftest
"""

from __future__ import annotations

import argparse
import random
import re
import shutil
import sys
import zipfile
from datetime import datetime
from pathlib import Path

FIRST_M = ["Alan", "Brian", "Colin", "Derek", "Gordon", "Keith", "Martin",
           "Neil", "Philip", "Roger", "Trevor", "Graham", "Ian", "Barry"]
FIRST_F = ["Angela", "Carol", "Diane", "Gillian", "Janet", "Karen", "Linda",
           "Marion", "Pauline", "Sandra", "Susan", "Valerie", "Wendy", "Joan"]
# for classifying names the generator invented, so replacements keep gender
KNOWN_M = set(FIRST_M) | {
    "Stephen", "Steve", "Paul", "John", "David", "Michael", "James", "Robert",
    "Richard", "Peter", "Mark", "Andrew", "Simon", "Joel", "Gareth", "Thomas",
    "Tom", "Daniel", "Christopher", "Chris", "Nigel", "Stuart", "Adrian",
    "Edward", "George", "Henry", "William", "Jack", "Harry", "Oliver", "Ade"}
KNOWN_F = set(FIRST_F) | {
    "Alison", "Ruth", "Hannah", "Jane", "Louise", "Sarah", "Emma", "Claire",
    "Nadia", "Grace", "Isla", "Mary", "Elizabeth", "Anne", "Helen", "Julia",
    "Rachel", "Rebecca", "Laura", "Sophie", "Lucy", "Katherine", "Margaret",
    "Patricia", "Tanisha", "Fiona", "Sandra", "Marie", "Alice", "Ellen"}
SURNAMES = ["Ashworth", "Bellamy", "Crowther", "Dunmore", "Eastwood", "Fenwick",
            "Garrard", "Haslam", "Kendrick", "Lockwood", "Marchant", "Norbury",
            "Ollerton", "Pemberton", "Quiller", "Redfern", "Stanmore", "Tilbury",
            "Underhill", "Whitlock"]
STREETS = ["Ashfield Close", "Birchmount Road", "Cedar Walk", "Denby Lane",
           "Elmswood Avenue", "Foxglove Rise", "Granary Court", "Hollybank Drive"]
# distinctive first words for street/building names found mid-transcript
STREET_WORDS = ["Ashdene", "Braemar", "Camrose", "Delford", "Eastcote",
                "Fairholme", "Gorsewood", "Hazelmere", "Kelsworth", "Linfield"]
# distinctive first words for employer/company names
COMPANY_WORDS = ["Ravenscroft", "Eastfield", "Bramwell", "Halford", "Croxley",
                 "Westerby", "Aldington", "Stonebridge", "Merefield", "Danehurst"]
TOWNS = [("St Albans", "AL1"), ("Guildford", "GU2"), ("Reading", "RG4"),
         ("Maidstone", "ME15"), ("Chelmsford", "CM2"), ("Woking", "GU22")]

DIGIT_WORDS = {"0": ("zero", "oh", "nought"), "1": ("one",), "2": ("two",),
               "3": ("three",), "4": ("four",), "5": ("five",), "6": ("six",),
               "7": ("seven",), "8": ("eight",), "9": ("nine",)}

NAME_KEYS = re.compile(
    r"^(Full name|Known as|Spouse name|Adviser|Dependant \d+ name):\s*(.+)$",
    re.M,
)


def _rand_digits(rng: random.Random, n: int) -> str:
    return "".join(rng.choice("0123456789") for _ in range(n))


def _same_shape_token(rng: random.Random, token: str) -> str:
    """A fresh token with the same letter/digit structure as the original."""
    out = []
    for ch in token:
        if ch.isdigit():
            out.append(rng.choice("0123456789"))
        elif ch.isalpha():
            pool = "ABCDEFGHJKLMNPRSTVWXYZ"
            out.append(rng.choice(pool) if ch.isupper() else rng.choice(pool).lower())
        else:
            out.append(ch)
    return "".join(out)


def _spoken_pairs(all_text: str, old_token: str, new_token: str) -> list[tuple[str, str]]:
    """Old->new pairs for spoken renderings of an identifier.

    Transcripts speak identifiers as words ("NP four one, six eight, two two, B",
    "oh seven eight one one, two zero four six six three", "WD three, five PJ").
    Given the canonical old/new tokens (spaces ignored), find every spoken form
    of the old token in the text and rebuild it for the new token, preserving
    the exact separator/letter-grouping style of each occurrence.
    """
    old_chars = [c for c in old_token if not c.isspace()]
    new_chars = [c for c in new_token if not c.isspace()]
    if len(old_chars) != len(new_chars):
        return []
    parts = []
    for ch in old_chars:
        if ch.isdigit():
            parts.append("(%s)" % "|".join(DIGIT_WORDS[ch]))
        else:
            parts.append("(%s)" % re.escape(ch))
    pattern = re.compile(r"\b" + r"[\s,]*".join(parts) + r"\b")
    pairs = []
    for m in pattern.finditer(all_text):
        out, pos = [], m.start()
        for i, new_ch in enumerate(new_chars, start=1):
            out.append(m.string[pos:m.start(i)])          # separator as spoken
            old_word = m.group(i)
            if new_ch.isdigit():
                words = DIGIT_WORDS[new_ch]
                # keep the speaker's style for zero ("oh" vs "zero")
                out.append(old_word if old_word in words
                           else ("oh" if new_ch == "0" and old_word == "oh" else words[0]))
            else:
                out.append(new_ch)
            pos = m.end(i)
        pairs.append((m.group(0), "".join(out)))
    return pairs


def apply_replacements(text: str, replacements: list[tuple[str, str]]) -> str:
    """Apply pairs in order; whole-word for plain names so a pair like
    "Paul" -> "Gordon" cannot corrupt an already-placed "Pauline"."""
    for old, new in replacements:
        if old.isalpha():
            text = re.sub(rf"\b{re.escape(old)}\b", new, text)
        else:
            text = text.replace(old, new)
    return text


def read_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    return re.sub(r"<[^>]+>", "", xml)


def patch_docx(path: Path, replacements: list[tuple[str, str]]) -> None:
    """Rewrite word/document.xml applying replacements, preserving all else.

    Replacements are applied to the raw XML. Names and identifiers render as
    single runs in write_docx.py output, so plain string replacement is safe;
    XML-special characters never appear in the tokens we generate.
    """
    with zipfile.ZipFile(path) as z:
        items = {i.filename: z.read(i.filename) for i in z.infolist()}
    xml = items["word/document.xml"].decode("utf-8")
    xml = apply_replacements(xml, replacements)
    items["word/document.xml"] = xml.encode("utf-8")
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in items.items():
            z.writestr(name, data)
    tmp.replace(path)


def build_replacements(seed_text: str, docx_texts: list[str],
                       rng: random.Random, new_surname: str | None) -> list[tuple[str, str]]:
    """Old->new pairs for names and identifiers, longest-first."""
    pairs: dict[str, str] = {}

    # --- people, from seed key lines -------------------------------------
    old_surname = None
    m = re.search(r"^Full name:\s*(.+)$", seed_text, re.M)
    full = m.group(1).strip() if m else ""
    parts = full.split()
    if parts:
        old_surname = parts[-1]
    surname = new_surname or rng.choice([s for s in SURNAMES if s != old_surname])

    all_text = seed_text + "\n" + "\n".join(docx_texts)

    person_firsts: dict[str, str] = {}
    used: set[str] = set()

    def new_first(old: str) -> str:
        if old not in person_firsts:
            if old in KNOWN_M:
                pool = FIRST_M
            elif old in KNOWN_F:
                pool = FIRST_F
            else:
                pool = FIRST_M + FIRST_F
            # skip names already present in the transcripts (e.g. a colleague
            # called Gordon) so a copy never collides with an existing character
            options = [n for n in pool if n != old and n not in used
                       and not re.search(rf"\b{n}\b", all_text)] \
                or [n for n in pool if n != old and n not in used] or pool
            pick = rng.choice(options)
            used.add(pick)
            person_firsts[old] = pick
        return person_firsts[old]

    client_first_old = parts[0] if parts else ""
    for key, value in NAME_KEYS.findall(seed_text):
        value = value.strip()
        vparts = value.split()
        if not vparts:
            continue
        if key == "Known as" and len(vparts) == 1:
            # the nickname follows the client's new first name
            pairs[value] = new_first(client_first_old)
            continue
        new_parts = [new_first(p) if i < len(vparts) - 1 else
                     (surname if p == old_surname else p)
                     for i, p in enumerate(vparts)]
        if key == "Adviser":
            # adviser keeps their own new surname, not the client's
            new_parts[-1] = rng.choice([s for s in SURNAMES
                                        if s not in (surname, vparts[-1])])
        pairs[value] = " ".join(new_parts)
        # each forename and the surname individually
        for old_p, new_p in zip(vparts, new_parts):
            if old_p != new_p and len(old_p) > 2:
                pairs.setdefault(old_p, new_p)

    if old_surname:
        pairs.setdefault(old_surname, surname)

    # --- identifiers -----------------------------------------------------
    # NI numbers and mobiles keep their valid prefixes/suffixes; everything
    # else is same-shape regenerated.
    for token in set(re.findall(r"\b[A-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b", all_text)):
        fresh = re.sub(r"\d", lambda _: rng.choice("0123456789"), token)
        fresh = fresh[:-1] + rng.choice("ABCD")
        pairs.setdefault(token, fresh)
    for token in set(re.findall(r"\b(?:07\d{3}\s?\d{6}|07\d{9})\b", all_text)):
        fresh = "07" + re.sub(r"\d", lambda _: rng.choice("0123456789"), token[2:])
        pairs.setdefault(token, fresh)
    for pat in [
        r"\b[A-Z]{2}\d{1,2}\s?\d[A-Z]{2}\b",               # postcode
        r"\b[A-Z]{1,4}\d{5,9}\b",                          # plan/policy/member refs
        r"\b\d{6,8}[A-Z]\b",                               # numeric ref with suffix
    ]:
        for token in set(re.findall(pat, all_text)):
            pairs.setdefault(token, _same_shape_token(rng, token))

    # emails, written and spoken ("steve dot cardew at btinternet dot com")
    for email in set(re.findall(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", all_text)):
        local = person_firsts.get(next(iter(person_firsts), ""), "client")
        fresh = f"{local.lower()}.{surname.lower()}@btinternet.com"
        pairs.setdefault(email, fresh)
        spoken_old = email.replace(".", " dot ").replace("@", " at ")
        spoken_new = fresh.replace(".", " dot ").replace("@", " at ")
        pairs.setdefault(spoken_old, spoken_new)

    # spoken renderings of NI numbers, phones and postcodes mapped above
    for old, new in list(pairs.items()):
        if re.fullmatch(r"[A-Z0-9\s]+", old) and any(c.isdigit() for c in old):
            for s_old, s_new in _spoken_pairs(all_text, old, new):
                pairs.setdefault(s_old, s_new)

    # postcodes that only ever appear spoken ("WD three, three AA") have no
    # written token to anchor on — discover them, mint a replacement, map all
    # their spoken variants
    word2digit = {w: d for d, ws in DIGIT_WORDS.items() for w in ws}
    word_alt = "|".join(word2digit)
    spoken_pc = re.compile(
        rf"\b([A-Z]{{2}})[\s,]+({word_alt})(?:[\s,]+({word_alt}))?"
        rf"[\s,]+({word_alt})[\s,]+([A-Z]{{2}})\b")
    known_compact = {k.replace(" ", "") for k in pairs
                     if re.fullmatch(r"[A-Z0-9\s]+", k)}
    for m in spoken_pc.finditer(all_text):
        digits = [word2digit[g] for g in m.groups()[1:4] if g]
        canonical = m.group(1) + "".join(digits[:-1]) + " " + digits[-1] + m.group(5)
        if canonical.replace(" ", "") in known_compact:
            continue
        known_compact.add(canonical.replace(" ", ""))
        fresh = _same_shape_token(rng, canonical)
        pairs.setdefault(canonical, fresh)
        for s_old, s_new in _spoken_pairs(all_text, canonical, fresh):
            pairs.setdefault(s_old, s_new)

    # employer / company name: replace the distinctive first word everywhere
    m = re.search(r"^Employer:\s*(.+)$", seed_text, re.M)
    if m:
        first = m.group(1).strip().split()[0]
        if len(first) > 3:
            pairs.setdefault(first, rng.choice(
                [w for w in COMPANY_WORDS if w != first]))

    # street address + town (seed "Address line 1/City/Postcode" style and inline)
    m = re.search(r"^Address line 1:\s*(.+)$", seed_text, re.M)
    if m:
        old_street = m.group(1).strip()
        num = re.match(r"(\d+)\s+(.*)", old_street)
        # keep the house number (it is often spoken as a word) — rename the street
        new_street_name = rng.choice(STREETS)
        if num:
            pairs.setdefault(old_street, f"{num.group(1)} {new_street_name}")
            pairs.setdefault(num.group(2), new_street_name)
        else:
            pairs.setdefault(old_street, new_street_name)
    m = re.search(r"^City:\s*(.+)$", seed_text, re.M)
    if m:
        town, _ = rng.choice(TOWNS)
        pairs.setdefault(m.group(1).strip(), town)

    # streets/buildings introduced mid-transcript ("Merrow Court", "Bridge Road")
    street_words = [w for w in STREET_WORDS]
    rng.shuffle(street_words)
    for sm in re.finditer(
            r"\b([A-Z][a-z]{3,})\s+"
            r"(Court|Rise|Road|Lane|Close|Avenue|Gardens|Drive|Crescent|Walk)\b",
            all_text):
        first = sm.group(1)
        if first in pairs or any(first in k for k in pairs):
            continue
        pairs[first] = street_words.pop() if street_words else _same_shape_token(rng, first)

    # longest-first so "Stephen Paul Cardew" wins over "Stephen" and "Cardew"
    return sorted(pairs.items(), key=lambda kv: -len(kv[0])), surname


def duplicate(src: Path, out_root: Path | None, new_surname: str | None,
              rng: random.Random | None = None) -> Path:
    rng = rng or random.Random()
    src = src.expanduser().resolve()
    seed_path = src / "seed.md"
    if not seed_path.exists():
        sys.exit(f"error: {src} has no seed.md — not a journey directory")
    seed_text = seed_path.read_text()
    docx_files = sorted(src.glob("*.docx"))
    docx_texts = [read_docx_text(p) for p in docx_files]

    replacements, surname = build_replacements(seed_text, docx_texts, rng, new_surname)

    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    out_root = (out_root or src.parent).expanduser().resolve()
    dst = out_root / f"client-journey-{surname.lower()}-{stamp}"
    shutil.copytree(src, dst)

    (dst / "seed.md").write_text(apply_replacements(seed_text, replacements))
    for p in sorted(dst.glob("*.docx")):
        patch_docx(p, replacements)

    print(f"created {dst}")
    print("mapping:")
    for old, new in replacements:
        if " " in old or old[0].isupper():
            print(f"  {old}  ->  {new}")
    return dst


def _selftest() -> None:
    rng = random.Random(7)
    t = _same_shape_token(rng, "GPP4772196")
    assert re.match(r"^[A-Z]{3}\d{7}$", t) and t != "GPP4772196"
    pairs, surname = build_replacements(
        "# Jo Cardew\n\nFull name: Stephen Alan Cardew\nKnown as: Steve\n"
        "Address line 1: 9 Beechwood Rise\nCity: Rickmansworth\n"
        "National Insurance number: NP 41 68 22 B\nAdviser: Ruth Delaney\n"
        "Email: steve.cardew@btinternet.com\n"
        "Employer: Thameshall Precision Components Limited\n",
        ["plan GPP4772196 and policy B04117296 call 07811 204663 "
         "postcode WD3 5PJ. Email's steve dot cardew at btinternet dot com. "
         "National Insurance NP four one, six eight, two two, B. "
         "National Insurance NP four one six eight two two B. "
         "Mobile is oh seven eight one one, two zero four six six three. "
         "Postcode WD three, five PJ. Flat six is WD three, three AA "
         "and also WD three three AA. Flat six, Merrow Court, "
         "eighteen Bridge Road, works at Thameshall Precision Components."],
        rng, None,
    )
    d = dict(pairs)
    assert "Cardew" in d and d["Cardew"] == surname != "Cardew"
    assert d["Steve"] == d["Stephen"] and d["Stephen"] in FIRST_M
    assert d["Ruth"] in FIRST_F
    assert "GPP4772196" in d and "B04117296" in d
    assert d["NP 41 68 22 B"][-1] in "ABCD"
    assert d["07811 204663"].startswith("07")
    # spoken forms follow their written counterparts
    spoken_email = "steve dot cardew at btinternet dot com"
    assert spoken_email in d and d[spoken_email] == \
        d["steve.cardew@btinternet.com"].replace(".", " dot ").replace("@", " at ")
    spoken_ni = "NP four one, six eight, two two, B"
    assert spoken_ni in d and d[spoken_ni].startswith("NP ")
    spoken_mob = "oh seven eight one one, two zero four six six three"
    assert spoken_mob in d and d[spoken_mob].startswith("oh seven")
    spoken_pc = "WD three, five PJ"
    assert spoken_pc in d
    # spoken NI digits track the regenerated written NI
    new_ni_digits = [c for c in d["NP 41 68 22 B"] if c.isdigit()]
    said = d[spoken_ni]
    for word_digit, digit in zip(
            [w for w in re.split(r"[\s,]+", said) if w in
             {w for ws in DIGIT_WORDS.values() for w in ws}], new_ni_digits):
        assert word_digit in DIGIT_WORDS[digit]
    # employer and mid-transcript streets are renamed
    assert "Thameshall" in d and d["Thameshall"] in COMPANY_WORDS
    assert "Merrow" in d and "Bridge" in d and d["Merrow"] != d["Bridge"]
    # applying all pairs longest-first leaves no original identity behind
    text = ("Steve Cardew of 9 Beechwood Rise. steve dot cardew at btinternet "
            "dot com. NP four one six eight two two B. Merrow Court. "
            "Thameshall Precision Components.")
    text = apply_replacements(text, sorted(d.items(), key=lambda kv: -len(kv[0])))
    for leak in ["Steve", "Cardew", "steve", "cardew", "Beechwood", "Merrow",
                 "Thameshall", "four one six eight two two"]:
        assert leak not in text, (leak, text)
    # spoken-only postcode (never written anywhere) is still discovered
    pc_text = apply_replacements(
        "the flat is WD three, three AA and also WD three three AA",
        sorted(d.items(), key=lambda kv: -len(kv[0])))
    assert "WD three" not in pc_text and "three AA" not in pc_text, pc_text
    assert apply_replacements("Pauline waved to Paul", [("Paul", "Gordon")]) \
        == "Pauline waved to Gordon"
    print("selftest ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("journey_dir", nargs="?", help="existing journey directory")
    ap.add_argument("--surname", help="use this surname instead of inventing one")
    ap.add_argument("--out-dir", help="parent for the new directory (default: same as source)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        _selftest()
        return
    if not args.journey_dir:
        ap.error("journey_dir is required (or --selftest)")
    duplicate(Path(args.journey_dir),
              Path(args.out_dir) if args.out_dir else None,
              args.surname)


if __name__ == "__main__":
    main()
