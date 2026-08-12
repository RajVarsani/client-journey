# client-journey

Generate a multi-year synthetic financial-advice client journey as Word
documents.

One command produces a household that does not exist, plots their financial life
across several years, and writes every meeting twice: once as the adviser's
written notes, once as a speaker-labelled transcript of the conversation. Upload
them to whatever you are testing.

## Install

```bash
npx skills add RajVarsani/client-journey
```

## Use

```
/client-journey
/client-journey 2 people, 5 meetings
/client-journey 3 people, 6 meetings, high net worth, output to ~/Desktop
```

Everything is optional. The defaults are a couple, five meetings, UK, mass
affluent, written to a new timestamped directory under `~/Downloads`.

## What you get

```
~/Downloads/client-journey-whitfield-20260813-1042/
├─ client-seed.json      minimal record to create the client in a CRM by hand
├─ journey.json          the household's true state after each meeting
├─ JOURNEY.md            the story in one page
└─ docs/
   ├─ 01-onboarding-2021-09-14-notes.docx
   ├─ 01-onboarding-2021-09-14-transcript.docx
   ├─ 02-annual-review-2022-10-03-notes.docx
   └─ ...
```

The first meeting is onboarding, the rest are annual reviews. Each one applies a
planned life event: a promotion, a new child, a redundancy, an inheritance, a
market fall, a retirement date moving.

## Why two documents per meeting

They are two records of the same event and every figure in them matches. That
makes them a matched pair: run both through your extraction pipeline, diff the
results, and you learn whether it is weaker on speech than on prose.

Because the intended facts are also written to `journey.json`, you have ground
truth. What was meant, what the documents said, and what came out are three
things you can compare.

## Design notes

**The whole arc is plotted before any document is written.** Generating meetings
independently produces documents that are individually plausible and collectively
contradictory. Meetings are therefore written strictly in sequence, each one
reading the state the previous one left behind.

**Facts never live only in a table.** Some `.docx` extractors iterate paragraphs
and ignore tables entirely, so a figure that appears only in a table is invisible
to them. Tables are allowed as visual summary; the content is always repeated in
prose. This is verified before a run is reported as successful.

**No dependencies.** A `.docx` is a zip of XML, so `scripts/write_docx.py` builds
one with the standard library. Nothing to `pip install`, nothing to fail on
someone else's machine. Verify it in your environment with:

```bash
python3 skills/client-journey/scripts/write_docx.py --selftest
```

## Everything here is invented

Never point this at real client data. It makes up people, employers, providers
and policy numbers. Any resemblance to a real person is coincidence.

## Licence

MIT
