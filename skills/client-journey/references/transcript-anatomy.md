# How a meeting transcript reads

The transcript and the notes describe the same meeting. Every figure must match.
They are two records of one event.

## Shape

```
# <Meeting type> - <Client names>

**Date:** <full date>
**Participants:** <name (role)>, one per line
**Duration:** <approximate>

---

**Adviser:** ...

**Tom:** ...
```

Speaker label in bold, then the speech. One blank line between turns. Use first
names for clients and either the adviser's name or "Adviser" consistently within
a document.

Timestamps are optional. If used, put them at the start of the line as
`[00:14:32]` and only every few turns, the way a real diarised transcript
samples them rather than stamping every utterance.

## Length

- Onboarding transcript: 2,500 to 4,000 words. A first meeting is long.
- Annual review transcript: 1,200 to 2,000 words.

A real hour of conversation is closer to 9,000 words. Do not attempt that. Write
the parts that carry information and let the pacing imply the rest.

## Making it sound like speech

This is the hard part and the reason the transcript is worth generating
separately from the notes.

- People do not speak in complete sentences. Let them trail off and restart.
- Include the natural fillers, sparingly: "sort of", "I mean", "right", "yeah".
  Enough to sound human, not so much that it becomes parody.
- The adviser asks a question, the client answers a slightly different question,
  and the adviser asks again. This happens constantly in real meetings.
- Couples interrupt and correct each other. One of them remembers the number and
  the other does not.
- Numbers get stated imprecisely and then pinned down:
  "It's about sixty. Sixty-two, actually, I saw the statement last week."
- Someone goes to find a document and comes back with it.
- There is small talk at the start and logistics at the end.

## Structure of the conversation

1. Opening, rapport, a sentence on what today is for
2. Recap of anything outstanding from last time, for review meetings
3. The substance, which is where the facts come out
4. Recommendations, with the client pushing back on at least one
5. Agreed actions, read back by the adviser
6. Scheduling the next meeting and closing

## Deliberate difficulty

Include at least two of these per transcript. They are the cases that separate a
good extraction pipeline from a mediocre one.

- A number said, then corrected a few turns later. The later one is correct.
- A figure given as a range: "somewhere between twenty and twenty-five thousand"
- A fact attributed to the wrong person, then corrected: "that's mine, not hers"
- A pension or policy referred to by a nickname before its real name is given
- Crosstalk where two people answer at once
- Something the client explicitly does not want recorded or acted on yet

## Rules

- Every figure must match the notes for the same meeting exactly.
- Speaker labels must be consistent within a document.
- No tables in a transcript. People do not speak in tables.
- The correction always comes after the error, never before.
