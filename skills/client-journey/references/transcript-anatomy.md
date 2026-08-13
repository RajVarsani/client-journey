# How a meeting transcript reads

The transcript is the entire product. Everything the pipeline should extract has
to be spoken aloud, because nothing else gets uploaded.

## Shape

```
# <Meeting type> - <Client names>

**Date:** <full date>
**Participants:** <name (role)>, one per line
**Duration:** <approximate>

---

**Priya:** ...

**Tom:** ...
```

Speaker label in bold, then the speech, one blank line between turns. First names
throughout. Keep labels identical within a document.

Timestamps are optional. If used, put `[00:14:32]` at the start of a line and
only every ten turns or so, the way a real diarised transcript samples them.

## Length

- **Onboarding: 6,000 to 9,000 words**
- **Annual review: 3,500 to 5,000 words**

A real hour and a half of conversation is roughly this. Length is not padding
here, it is coverage: a fact-find meeting genuinely walks through income,
expenditure, every pension, every policy, goals, risk and health, and each of
those is several minutes of back and forth.

Never write `[conversation continues]` or any equivalent. If a topic is worth
covering, write the turns.

## Making it sound like speech

- People do not talk in complete sentences. Let them trail off, restart, and
  answer a slightly different question from the one asked.
- Fillers, sparingly: "sort of", "I mean", "right", "yeah". Enough to sound
  human, not so much it becomes parody.
- The adviser asks, the client half answers, the adviser asks again. This is
  most of what a real fact-find sounds like.
- Where there is more than one client they interrupt and correct each other.
  One remembers the number, the other does not.
- Numbers arrive imprecisely and get pinned down: "It's about sixty. Sixty-two,
  actually, I saw the statement last week."
- Someone leaves the room to find a statement and comes back with it.
- Small talk at the start. Logistics and diary at the end.
- The adviser explains things, sometimes at length. Clients ask what a word
  means. Fees and charges get discussed and slightly haggled over.

## What a full meeting actually covers

Onboarding should walk most of `fact-domain.md`. Roughly:

1. Opening, rapport, what today is for, how the adviser charges
2. Why they came, and what is worrying them
3. Family, dependants, who relies on whom
4. Employment, income, benefits, bonus, what the pension scheme does
5. Expenditure, line by line, and the surplus that falls out of it
6. Every pension: provider, value, type, what they think it does
7. Investments, ISAs, cash, and where it is all held
8. Property and mortgage, rate, when it ends
9. Debts, honestly, including the ones they forgot
10. Protection, what they have, what work gives them, the gap
11. Goals, with amounts and dates, and which matters most
12. Risk conversation, and the client saying something that contradicts it
13. Health, and anything that affects cover
14. Wills, estate, previous gifts
15. What happens next, actions, who does what, next meeting

An annual review revisits what changed, chases last time's actions, works
through the year's event in depth, and re-runs the parts of the fact-find that
event touched.

## Deliberate difficulty

Include at least three per transcript. These are what separate a good extraction
pipeline from a mediocre one.

- A number stated, then corrected several turns later. The later one is right.
- A figure given as a range: "somewhere between twenty and twenty-five thousand"
- A fact attributed to the wrong person, then corrected: "that's mine, not hers"
- A pension or policy called by a nickname before its real name comes out
- Two people answering at once
- Something the client explicitly does not want acted on yet
- An action from last meeting that was not done, and why

## Rules

- Every figure agrees with every earlier transcript unless someone says it changed
- Speaker labels consistent within a document
- No tables
- Corrections always come after the error, never before
- Each meeting opens differently from the one before
