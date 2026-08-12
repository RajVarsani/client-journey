---
name: client-journey
description: Generate a multi-year synthetic financial-advice client journey as Word documents. Produces an onboarding meeting plus annual reviews, each written twice, once as adviser meeting notes and once as a speaker-labelled transcript, alongside a CRM-ready client seed record and a continuity-checked state ledger. Use when you need realistic fact-find test data, demo client histories, or ground-truth documents for testing document extraction pipelines.
---

# Client Journey Generator

Invents a household, plots their financial life across several years, and writes
every meeting as uploadable `.docx` files.

The output is designed to survive being run through a real extraction pipeline.
Documents that merely look realistic are easy. Documents that stay consistent
with each other across five years are the hard part, and that is what this
procedure protects.

## When to use

- Seeding a demo CRM with a client who has actual history
- Producing test data for fact-find extraction, dedup, and update paths
- Ground truth for measuring extraction quality, since the intended facts are
  recorded alongside the documents

## When not to use

- Real client data. Never feed this real people. It invents everything.
- Audio or video. It writes documents only.

## Inputs

Parse the user's free text for these. Every one has a default, so
`/client-journey` with no arguments is valid.

| Input | Default | Notes |
|---|---|---|
| `people` | 2 | 1 is a single client. 2 is a couple. 3+ adds adult children, a parent, or a business partner |
| `meetings` | 5 | First is onboarding, the rest are annual reviews |
| `start_year` | today minus (`meetings` - 1) years | So the last meeting lands near today |
| `output_dir` | `~/Downloads` | A new timestamped directory is always created inside it |
| `region` | UK | Drives currency, tax wrappers, and product names |
| `wealth` | mass affluent | One of: emerging, mass affluent, high net worth |
| `crm` | generic | `plannr`, `intelliflo`, or `generic`. Only shapes `client-seed.json` |

Ask the user only if something is genuinely contradictory. Otherwise take the
defaults and say which ones you used.

## Output

Create a fresh directory, never write into an existing one:

```
<output_dir>/client-journey-<surname>-<YYYYMMDD-HHMM>/
├─ client-seed.json      minimal record to create the client in a CRM by hand
├─ journey.json          the household's true state after each meeting
├─ JOURNEY.md            the story in one page, for humans
└─ docs/
   ├─ 01-onboarding-<YYYY-MM-DD>-notes.docx
   ├─ 01-onboarding-<YYYY-MM-DD>-transcript.docx
   ├─ 02-annual-review-<YYYY-MM-DD>-notes.docx
   ├─ 02-annual-review-<YYYY-MM-DD>-transcript.docx
   └─ ...
```

Keep the `.md` source of each document next to the `.docx`. It costs nothing and
makes diffing what you wrote against what got extracted trivial.

## Procedure

Follow these in order. The ordering is what makes the journey coherent.

### Step 1. Cast the household

Invent the people. Names, ages and dates of birth, occupations, employer,
income, where they live, family, and the reason they sought advice in the first
place. Give them a specific reason, not a generic one. "Inherited £40,000 from
an aunt and does not know what to do with it" produces a better five years than
"wants financial planning".

Read `references/fact-domain.md` for what a fact-find actually holds.

Write `client-seed.json` and the opening state of `journey.json`.

Keep the seed deliberately thin: names, DOBs, contact details, address,
relationships. It is what an adviser types in before the first meeting. Meeting
one is what fleshes it out.

### Step 2. Plot the whole arc before writing any document

This step is not optional and cannot be merged into step 3.

Choose one significant beat per year from `references/life-events.md`, plus the
small drift that happens anyway: salaries rise, mortgages amortise, portfolios
move, children get older.

Write the entire skeleton into `journey.json` up front, every year, before a
single document exists. Plotting first is the only thing that stops year four
from contradicting year two.

Check the arc against the coverage requirements in
`references/continuity-rules.md` before continuing. The journey must include at
least one of each hard transition, because those are the cases that break real
pipelines.

### Step 3. Write each meeting in sequence

**Never generate meetings in parallel.** Parallel generation produces documents
that are individually plausible and collectively contradictory, which is the
exact failure this skill exists to avoid.

For each meeting N, in order:

1. Read the state after meeting N-1 from `journey.json`
2. Apply that year's planned beat
3. Write the notes markdown, following `references/meeting-anatomy.md`
4. Write the transcript markdown, following `references/transcript-anatomy.md`
5. Render both to `.docx`
6. Write the state after meeting N back to `journey.json`

The notes and the transcript describe **the same meeting** and must agree on
every number. They are two records of one event, not two events. This is what
makes them useful as a matched pair: extract from both, diff the results, and
you learn whether the pipeline is weaker on speech than on prose.

### Step 4. Validate

Run every check in `references/continuity-rules.md` over `journey.json` and the
documents. Report failures as a list and fix the offending document. Do not
report success on a run with unresolved failures.

### Step 5. Write JOURNEY.md and report

One page: the household, the arc year by year, and a table of which facts
changed in which meeting. Then tell the user where the files are and which
defaults you applied.

## Hard rules

**Facts must never live only in a table.** Some extractors read `.docx`
paragraphs and ignore tables entirely, so a figure that appears only in a table
is invisible to them. Tables are permitted as visual summary, but every fact in
a table must also appear in prose or a bullet somewhere in the same document.
This is verified in step 4.

**Money carries forward.** A figure stated in year two stays that figure in year
three unless a document says it changed. Silent drift is the most common way
generated journeys go wrong.

**Ages follow dates of birth.** Compute them at each meeting date. Do not
restate an age from a previous document.

**Nothing disappears.** Policies, jobs and accounts are ceased, transferred or
surrendered, with a date and a reason. They are never dropped.

**Vary the prose.** If every meeting opens the same way the corpus is useless
for testing extraction. Change who speaks first, what goes wrong, and how the
adviser structures the conversation.

## Rendering

`scripts/write_docx.py` converts markdown to `.docx` with no third-party
dependencies:

```bash
python3 scripts/write_docx.py meeting.md meeting.docx
python3 scripts/write_docx.py --selftest
```

Supported: `#`/`##`/`###` headings, paragraphs, `- ` bullets, `**bold**` inline,
and pipe tables. Run `--selftest` once before a batch if the environment is
unfamiliar.
