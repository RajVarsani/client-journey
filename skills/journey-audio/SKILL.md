---
name: journey-audio
description: Render client-journey meeting transcripts to spoken audio using Gemini multi-speaker text-to-speech. Takes a journey directory (or a single transcript .docx/.md) and produces one MP3 per meeting with distinct voices for adviser and client, for testing audio-upload and transcription pipelines with known ground truth.
---

# Journey Audio Generator

Turns the transcripts a client-journey run produced into spoken meeting audio,
so the same ground truth can be pushed through an audio-upload pipeline instead
of (or as well as) the document path.

## Usage

```bash
python3 scripts/tts_audio.py <journey_dir>            # every *.docx in the dir
python3 scripts/tts_audio.py <file.docx>              # one transcript
python3 scripts/tts_audio.py <journey_dir> --voices "Ruth=Kore,Steve=Puck"
python3 scripts/tts_audio.py --selftest               # offline parse/chunk test
```

Each transcript becomes `<same-name>.mp3` next to it. Nothing else is written.

## API key

The script reads `GEMINI_API_KEY` (falling back to `GOOGLE_API_KEY`) from the
environment. **If neither is set, do not guess and do not hunt through dotfiles:
ask the user for the key**, then pass it with `--api-key` or export it for the
command. The script exits with a clear message in this case rather than failing
cryptically.

## What the script does

- Extracts dialogue from the `.docx` (or `.md`): speaker-labelled turns only;
  the title, date, participants and timestamp lines are not spoken.
- Assigns one prebuilt voice per speaker, chosen by likely gender of the first
  name with a stable fallback order. Override per speaker with `--voices`.
- Chunks the conversation on turn boundaries to stay inside the TTS request
  limit, requests each chunk with Gemini's multi-speaker speech config, and
  concatenates the returned PCM.
- Encodes MP3 via `ffmpeg`. If ffmpeg is not installed it writes `.wav`
  instead (stdlib) and says so — tell the user which one they got.

## Constraints worth knowing

- Gemini multi-speaker TTS supports **two voices per request**. Transcripts
  with a third speaker get the extra speakers folded onto the second voice, and
  the script prints a warning. Adviser-and-client transcripts are unaffected.
- A full onboarding transcript is many chunks; expect a couple of minutes per
  document and non-trivial API usage. Say roughly how many chunks were rendered
  when reporting back.
- Generated speech is clean studio audio. It tests the pipeline's plumbing and
  extraction, not its noise robustness.

## Report

Tell the user the files written, their durations, and the voice assignment.
Nothing more.
