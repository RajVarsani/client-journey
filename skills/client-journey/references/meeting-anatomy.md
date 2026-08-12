# How adviser meeting notes are structured

Written notes, not the transcript. See `transcript-anatomy.md` for that.

Real notes mix structure and prose. Pure bullet points extract too easily and
teach you nothing about how a pipeline handles running text. Pure prose is
unlike anything an adviser writes. The mixture is the point.

## Shape

```
# <Meeting type> - <Client names>

**Date:** <full date>
**Attendees:** <names, with role in brackets for the adviser>
**Location:** <office, client home, video call>
**Duration:** <approximate>

## Purpose
One or two sentences. Why this meeting happened.

## Discussion
Prose. Several paragraphs. The bulk of the document.

## Facts updated
Bullets. What changed, from what, to what.

## Recommendations discussed
Prose or bullets. What was advised and the reasoning.

## Agreed actions
Bullets, each with an owner and a due date.

## Next review
One line.
```

## Length

- Onboarding notes: 800 to 1,200 words. It covers a lot of ground.
- Annual review notes: 500 to 800 words.

## Writing the discussion section

This is where the value is. It should read as though a person wrote it shortly
after the meeting, from memory and a legal pad.

- Write in the past tense, third person, about the clients by first name
- Include the reasoning, not only the conclusion. "Tom was reluctant to increase
  contributions until the mortgage rate is fixed" is worth more than "agreed to
  review contributions"
- Include the things that did not resolve. Real meetings end with loose ends
- Let figures appear naturally in sentences, not only in the facts section
- Mention who said what when the clients disagreed, because they often do

## Deliberate imperfections

Include some of these. They are what makes the corpus worth testing against.

- A figure given as approximate: "around £45,000, he will confirm"
- A fact the client was unsure of: "believes the scheme is defined benefit but
  will check the annual statement"
- Something deferred to the next meeting
- A correction of something recorded at the previous meeting
- An action from last time that was not completed

## Rules

- Every fact stated in a table must also appear in prose or a bullet. Some
  extractors read paragraphs only and ignore tables entirely.
- Never restate an age. Ages come from the date of birth at the meeting date.
- Vary the opening between meetings. Do not start every set of notes the same
  way.
