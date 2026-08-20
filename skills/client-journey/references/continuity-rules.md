# Continuity rules

Coverage is checked in step 1b against the arc scratch file. Validation is run in
step 3 against the finished transcripts.

There is no ledger in the output. The arc scratch file plus the transcripts
already written are the state. Read them before writing the next meeting, and
delete the scratch file at the end of the run.

`seed.md` is basic details only and carries no figures, so it is never the
authority on money. If a number is in `seed.md`, that is a bug.

## Coverage, checked in step 1b

The arc must contain at least one of each. These are the transitions that break
real pipelines, and an arc without them is only a demo.

| Transition | What it means | Why it matters |
|---|---|---|
| Value change | An existing fact takes a new value | Does it update, or duplicate |
| Entity added | Something new appears mid-journey | The common, easy case |
| Entity ceased | A policy or job ends, with date and reason | Does it cease or silently vanish |
| Vague then pinned | Approximate one year, exact the next | Does the exact value supersede |
| Stated then corrected | Wrong figure corrected in the same meeting | Does the later value win |
| Ownership change | Sole to joint, or moved between people | Does it reattach to the right person |
| Restated unchanged | A fact repeated at the same value | Does it duplicate on re-mention |

Also require at least one action carried over incomplete between meetings.

## Validation, run in step 3

Report failures as a list and fix the transcript. Do not report success with
failures outstanding.

### Dates

- Meeting dates strictly increase
- Consecutive meetings 10 to 14 months apart, unless a transcript explains the gap
- No transcript mentions an event dated after its own meeting
- Every stated age is consistent with the date of birth in `seed.md`
- `seed.md` uses DD/MM/YYYY throughout, one `Key: value` per line, no tables

### Money

- Every figure from an earlier transcript is either unchanged, or changed by
  someone saying so out loud. Silent drift is the failure this exists to catch.
- Balances move plausibly. A mortgage amortises, it does not jump.
- Income minus expenditure gives the surplus they discuss
- Currency symbols and separators consistent throughout

### People and entities

- Everyone named exists in `seed.md` or is introduced in dialogue
- Nothing present in an earlier transcript is absent later without someone
  saying it ended, with a date and a reason
- Provider and scheme names spelled identically everywhere. A pipeline cannot
  dedup "Aviva Pension" against "Aviva pension plan", and neither can a reviewer.

### The transcripts themselves

- **Length is at target.** Onboarding 6,000 to 9,000 words, reviews 3,500 to
  5,000 — or, on a `minimal`-profile run, onboarding 1,800 to 2,600 and reviews
  1,500 to 2,400. Check it, do not assume it.
- No `[conversation continues]` or any other placeholder standing in for dialogue
- No tables
- Speaker labels consistent within each document
- Each meeting opens differently from the one before
- Every fact in the arc for that year is actually spoken in that transcript
- Every `.docx` opens and its extracted text contains the client surname

### Output hygiene

- The directory contains `seed.md` and one `.docx` per meeting. Nothing else.
  No markdown copies, no JSON, no notes, no summary, no arc file.

## Verifying a rendered document

```bash
python3 -c "import sys; sys.path.insert(0,'scripts'); from write_docx import read_back; from pathlib import Path; t=read_back(Path('01-onboarding-2021-09-14.docx')); print(len(t.split()), 'words'); print(t[:600])"
```

Run this on at least the first and last transcript. It is the only check that
shows what an extractor sees rather than what Word displays, and it is the
cheapest way to confirm the length target was actually met.
