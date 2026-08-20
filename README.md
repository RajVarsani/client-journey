# client-journey

Generate a multi-year synthetic financial-advice client journey as full-length
meeting transcripts.

One command invents a household that does not exist, plots their financial life
across several years, and writes each meeting as a long adviser-to-client
conversation carrying every fact for that year. Upload them to whatever you are
testing.

## Install

```bash
npx skills add RajVarsani/client-journey
```

## Use

```
/client-journey                          one client, five meetings
/client-journey 6 meetings               one client, six meetings
/client-journey 2 people                 a couple, five meetings
/client-journey 3 people, high net worth, output to ~/Desktop
```

Everything is optional. **The default is one client**, an adviser-and-client
conversation, five meetings, UK, mass affluent, written to a new timestamped
directory under `~/Downloads`. Pass `2 people` for a couple, or `3+` to bring in
an adult child, a parent or a business partner.

## What you get

```
~/Downloads/client-journey-whitfield-20260813-1042/
├─ seed.md                              basic client details, one per line
├─ 01-onboarding-2021-09-14.docx
├─ 02-annual-review-2022-10-03.docx
├─ 03-annual-review-2023-10-11.docx
└─ ...
```

One seed file, one transcript per meeting. Nothing else. No notes documents, no
JSON ledgers, no markdown copies.

`seed.md` is deliberately thin: a one-line summary of the journey, then the
basic record as `Key: value`, one per line, dates as DD/MM/YYYY, so it can be
copied straight into a CRM. Every figure lives in the transcripts, because
meeting one is what fleshes the record out.

The first meeting is onboarding, the rest are annual reviews, each applying a
planned life event: a promotion, a new child, a redundancy, an inheritance, a
market fall, a retirement date moving.

## The transcripts are long on purpose

Onboarding runs 6,000 to 9,000 words. Annual reviews run 3,500 to 5,000. That is
roughly what an hour and a half of real conversation comes to.

Length here is coverage, not padding. A genuine fact-find meeting walks through
income, expenditure, every pension, every policy, goals, risk and health, and
each of those is minutes of back and forth. A short transcript is a summary
wearing a transcript's clothes, and it carries none of the difficulty a real one
does: the corrected figure, the range given instead of a number, the policy
called by a nickname, the fact attributed to the wrong spouse.

## Design notes

**The whole arc is plotted before any transcript is written.** Generating
meetings independently produces documents that are individually plausible and
collectively contradictory. Meetings are written strictly in sequence, each one
reading the seed and every transcript before it.

**Everything is spoken.** If a fact is not said out loud by someone in the room,
it does not exist. There is no notes document to fall back on.

**No tables.** People do not speak in tables, and some `.docx` extractors iterate
paragraphs and drop table content entirely, so a figure that lives only in a
table is invisible to them.

**No dependencies.** A `.docx` is a zip of XML, so `scripts/write_docx.py` builds
one with the standard library. Nothing to `pip install`, nothing to fail on
someone else's machine. Verify it with:

```bash
python3 skills/client-journey/scripts/write_docx.py --selftest
```

## Everything here is invented

Never point this at real client data. It makes up people, employers, providers
and policy numbers. Any resemblance to a real person is coincidence.

## Licence

MIT

## Duplicate a journey

```bash
python3 skills/client-journey/scripts/duplicate.py <journey_dir>
```

Clones a generated directory under a new invented identity in seconds — names,
NI number, contact details and every plan/policy number are regenerated; money,
dates and dialogue stay identical.

## journey-audio

A sibling skill in this repo renders the transcripts to spoken meeting audio
(one MP3 per meeting, two voices) via Gemini multi-speaker TTS. Needs
`GEMINI_API_KEY` and, for MP3, ffmpeg (falls back to WAV). See
`skills/journey-audio/SKILL.md`.
