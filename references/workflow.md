# Production workflow

## Common preparation

1. Determine the authorized stage from the user's explicit wording. Default to `sample-preview`.
2. Read the local project instructions and `package.json`; identify the existing package manager, lint/typecheck commands, Remotion entry point, compositions, and asset conventions.
3. Confirm absolute paths for the source media, project, and output directory. Create a new project beside the source only when the user requested that behavior and no suitable project exists.
4. Run media preflight:

   ```bash
   python /path/to/skill/scripts/media_preflight.py /absolute/path/source.mp4 --pretty
   ```

5. Inspect existing transcripts, captions, proxies, and project files before creating replacements. Reuse them only after confirming the source identity, duration, and timing match.

## Stage 1: `sample-preview`

### Transcript and captions

- Produce a complete Chinese verbatim transcript from the original spoken audio using an available transcription tool. Do not silently fabricate speech when transcription tooling is unavailable; report the missing capability and reuse a user-provided transcript only when its timing can be verified.
- Produce sentence/phrase timecodes plus both `captions.json` and `captions.srt`.
- Recommended JSON representation:

  ```json
  [
    {"startMs": 0, "endMs": 1800, "text": "示例字幕"}
  ]
  ```

- Listen-check names, product/software names, numbers, and English words against the source audio.
- Validate both caption files:

  ```bash
  python /path/to/skill/scripts/validate_captions.py captions.json captions.srt --max-chars 32
  ```

- Before visual implementation, send the user a concise progress update containing the transcript and caption paths and any uncertain terms. Continue without another approval unless an uncertainty would materially change the edit.

### Build the sample

- Choose a representative 15–45 second range that includes meaningful speech, at least one component transition, and any important number, product, or B-roll behavior the full video will rely on.
- Create a 480P or 720P sample composition. Keep preview and final compositions on one shared timeline/data model so approval transfers cleanly.
- Implement the accepted structure from `visual-rules.md`. Put source media and original audio in a presenter layer; put all other visuals in separate layers.
- Run the project's existing lint and typecheck commands. Inspect representative frames, then start Remotion Studio and play the sample continuously from frame 0.

Stop after delivering the Studio URL, composition name, sample time range, media specs, transcript/caption paths, visual inventory, audio choices, checks performed, and remaining work. Do not extend the full timeline or export the final MP4.

## Stage 2: `full-preview`

Only enter after explicit sample approval.

- Preserve the approved layout, palette, caption style, timing grammar, and component behavior. Do not redesign unless requested.
- Extend the shared timeline across the complete source.
- Validate captions again and run the existing lint/typecheck commands.
- Play the entire composition continuously from frame 0 in Studio. Check caption overlap and line breaks, face obstruction, blank frames, component timing, repeated/irrelevant B-roll, number animations, B-roll exits, and audio sync.

Stop after delivering the full Studio preview URL and QA summary. Do not export the final MP4.

## Stage 3: `final-render`

Only enter after explicit approval of the full Studio preview and an explicit final resolution.

- Render the confirmed composition at the requested 1080P, 2K, or 4K output settings without redesigning it.
- Confirm the original spoken audio is present and not masked.
- Run a structural probe and a full decode scan:

  ```bash
  python /path/to/skill/scripts/media_preflight.py /absolute/path/final.mp4 --pretty --decode-scan
  ```

- Compare actual output width, height, frame rate, duration, video/audio codecs, and stream durations against the expected composition. Investigate material audio/video duration differences instead of merely reporting them.
- Scrub the beginning, several transition boundaries, and the ending in addition to the complete decode scan.

Deliver the absolute output path and the complete QA result.
