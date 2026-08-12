# Continuity rules

Two jobs. Coverage requirements are checked in step 2, against the plotted arc.
Validation checks are run in step 4, against the finished documents.

## Coverage, checked in step 2

The arc must contain at least one of each. These are the transitions that break
real pipelines, and a journey without them is only a demo.

| Transition | What it means | Why it matters |
|---|---|---|
| Value change | An existing fact takes a new value | Does the pipeline update, or create a duplicate |
| Entity added | Something new appears mid-journey | The common case, and the easy one |
| Entity ceased | A policy or job ends, with a date and reason | Does it cease or silently vanish |
| Vague then pinned | Approximate one year, exact the next | Does the exact value supersede the estimate |
| Stated then corrected | A wrong figure, corrected in the same meeting | Does the later value win |
| Ownership change | Sole to joint, or transferred between people | Does it reattach to the right person |
| Restated unchanged | A fact repeated with the same value | Does it duplicate on re-mention |

Also require, across the whole arc:

- At least one fact that appears in the transcript but not the notes, and one
  the other way round. Advisers do not write down everything, and they write
  down things nobody said aloud.
- At least one action carried over incomplete from one meeting to the next.

## Validation, run in step 4

Report every failure as a list. Fix the offending document. Do not report a run
as successful with failures outstanding.

### Dates

- Meeting dates strictly increase
- Consecutive meetings are 10 to 14 months apart, except any deliberate gap,
  which a document must explain
- No document references an event dated after its own meeting date
- Every date of birth is consistent with every age stated anywhere

### Money

- Every figure present in meeting N-1 is either unchanged in N, or changed by a
  document that says so. Silent drift is the failure this exists to catch.
- Balances move plausibly. A mortgage amortises, it does not jump.
- Income and expenditure produce the surplus that gets discussed
- Currency symbols and thousands separators are consistent throughout

### Entities

- Nothing that existed in an earlier meeting is absent from `journey.json`
  later without an explicit cessation carrying a date and a reason
- Every person referred to by name exists in `client-seed.json` or was
  introduced by a document
- Provider and scheme names are spelled identically everywhere. A pipeline
  cannot dedup "Aviva Pension" against "Aviva pension plan" and neither can a
  reviewer.

### Documents

- For each meeting the notes and the transcript agree on every figure
- Every fact in a table also appears in prose or a bullet in the same document.
  Some extractors read `.docx` paragraphs and drop tables entirely, so a figure
  that lives only in a table is invisible to them.
- No transcript contains a table
- Speaker labels are consistent within each transcript
- Each document opens differently from the one before it
- Every `.docx` opens, and its extracted text contains the client surname

### Ledger

- `journey.json` has one state block per meeting, and the final block is the
  household as of the last meeting
- Every change in the ledger is attributable to a specific meeting
- `JOURNEY.md` agrees with the ledger

## Verifying a rendered document

The renderer can read its own output back without third-party packages:

```bash
python3 -c "import sys; sys.path.insert(0,'scripts'); from write_docx import read_back; from pathlib import Path; print(read_back(Path('docs/01-onboarding-notes.docx')))"
```

Use this on at least the first and last document of every run. It is the only
check that proves what an extractor will actually see, as opposed to what Word
displays.
