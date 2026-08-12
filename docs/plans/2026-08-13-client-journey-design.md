# client-journey skill, design record

Date: 13 August 2026

## Problem

Testing a fact-find extraction and CRM push pipeline needs client data with
history. A single meeting proves nothing about the paths that actually break:
updating an existing fact rather than duplicating it, matching an entity that is
already in the CRM, superseding an estimate with an exact value, ceasing a policy
rather than dropping it.

Real client data cannot be used. Hand-authoring five consistent years of meeting
records is slow enough that nobody does it twice.

## Decisions

**Output is documents, not API calls.** The skill writes `.docx` files that get
uploaded through the existing document path. No CRM integration, no audio, no
auto-upload. Named explicitly out of scope so the skill stays installable by
anyone rather than coupled to one platform.

**Both notes and transcript per meeting.** Two records of the same event, every
figure matching. A matched pair makes it possible to measure whether extraction
is weaker on speech than on prose, which one document alone cannot tell you.

**The model invents the story.** Considered a canonical state file with authored
deltas, which would be reproducible and give ground truth by construction. The
model-invented approach was chosen for effort and organic feel, accepting that
its known failure is quiet drift: a value that does not match last year, an age
that slips, a policy that disappears.

Two mitigations, neither of which constrains invention:

1. The whole arc is plotted into `journey.json` before any document is written.
   Contradiction between year two and year four is a planning failure, so it is
   caught at planning time.
2. A validation pass over the finished documents against explicit invariants.

**Meetings are written strictly in sequence.** Parallel generation is the
obvious speed-up and the specific thing that produces five individually
plausible, collectively contradictory documents. Called out as a hard rule
because it is the tempting mistake.

**Zero dependencies.** A `.docx` is a zip of XML parts, so the renderer builds
one with the standard library rather than requiring `python-docx`. For a skill
anyone can install, a `pip install` step is a failure surface with no upside.

## Finding: docx tables are silently dropped

Verified against the target pipeline
(`jupiter/src/internal/ingestion/extractor.py`). `_extract_docx` iterates
`doc.paragraphs` and nothing else. Table content never reaches the extractor.
The PDF path in the same module does handle tables, so the asymmetry is not
obvious from the outside.

Consequence for this skill: a fact that appears only in a table is invisible to
extraction while looking perfectly correct in Word. Every fact in a table is
therefore repeated in prose or a bullet, and that is a validation check rather
than a convention.

Consequence for the pipeline: this is arguably a bug worth raising separately.
Fact-find documents from real firms are heavily tabular.

## Structure

```
skills/client-journey/
├─ SKILL.md               the procedure, five steps
├─ scripts/write_docx.py  markdown to docx, standard library only
└─ references/
   ├─ fact-domain.md      what a fact-find holds
   ├─ meeting-anatomy.md  how written notes are structured
   ├─ transcript-anatomy.md  how spoken records read
   ├─ life-events.md      the beat catalogue
   └─ continuity-rules.md coverage requirements and validation checks
```

Depth lives in the references so `SKILL.md` stays a procedure and the agent
pulls only what the current step needs.

## Rejected

- **Audio generation.** Wanted eventually, not now. The local environment holds
  a live meeting-bot key, so the recording path is not somewhere to experiment.
- **Direct CRM writes.** Couples the skill to one vendor and makes it unsafe to
  run casually.
- **A fixed seeded corpus.** Regenerating on demand with different shapes is
  worth more than one canonical family everyone has already seen.
