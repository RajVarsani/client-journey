# CRM required fields, and how to voice them

Adviser CRMs (Intelliflo and friends) mark fields as required when a record is
pushed. An extraction pipeline fed by these transcripts will show a validation
error for every required field the conversation never stated. This is the
matrix of what must be spoken per entity, and the natural way to get it into
dialogue.

If a `schema-lookup.local.md` file exists next to SKILL.md, it points at a live
schema source that supersedes this table — read it first. This file is the
public, static fallback.

## Required per entity

| Entity | Required fields | Voice it as |
|---|---|---|
| Person | first name, last name | Passport-name question at onboarding |
| Dependant | first name, relationship | "Tell me about the children" |
| Income | owner, type, gross amount, frequency | Salary question; pin "about" numbers to exact ones |
| Expenditure | owner, amount, frequency (+ notes: synthesis-only) | One concrete line with a monthly figure |
| Asset | owner, type, description | Property/valuables walk-through with an ownership answer |
| Liability | owner | Balance, rate, fix-end date, term in one exchange |
| Cash account | owner, provider, account type, contribution amount + frequency | Name the bank, and always ask "is anything going into it?" — a spoken "no, nothing regular" satisfies the contributing pair |
| Investment | owner, provider, plan type, current value | Name the platform and the wrapper ("Hargreaves Lansdown, stocks and shares ISA") |
| DC pension | owner, provider, pension type, **plan number**, current value, contribution type + amount | Client reads the plan number from a statement, app login, or printed summary page |
| DB pension | owner, provider, pension type, **plan number**, guaranteed income, NRA | Once traced: administrator name, member reference, annual income, scheme NRA — all in the adviser's report-back |
| Protection | owner, life assured, provider, policy type, **policy number**, term, sum assured type | Client finds the policy number in an emailed annual statement |
| Goal | owner, amount (+ notes) | Target figure with an age or date attached |
| Vulnerability | owner, action taken, active | Adviser states the driver, the date recorded, and what changes in practice |

## Rules of thumb

- **An untraced product is allowed to fail.** A pension the client only
  half-remembers *should* produce a stub with required fields missing — that is
  a deliberate test. Complete it in a later meeting with administrator, member
  reference, income and NRA spoken.
- **Numbers read as digits.** Voice identifiers the way diarised STT renders
  them: "GPP4772196", "B04117296", "HEP81442" — letter prefix plus digits, said
  once, confirmed once by the adviser.
- **Synthesis-only fields are not your problem.** Expenditure notes, a provider
  for certificated paper shares (none exists) — the extractor must synthesize or
  the schema must relax. Never bend dialogue to fake them; leaving them
  unsatisfiable is part of the corpus's value.
- **Provider names spelled identically everywhere**, including across meetings —
  "Aviva" is not "Aviva Pensions".
