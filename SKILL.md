---
name: remotion-talking-head-production
description: Build Chinese talking-head videos in Remotion through gated sample-preview, full-preview, and final-render stages, including media preflight, Chinese transcription and captions, synchronized visual components, Studio playback QA, and final media validation. Use for producing or revising a Chinese真人口播 video in a Remotion project; do not use for generic editing advice or non-Remotion editors.
metadata:
  short-description: Three-stage Remotion talking-head production
---

# Remotion Talking-Head Production

Produce a Chinese真人口播 video while preserving the original spoken audio and keeping each irreversible or expensive stage behind explicit user confirmation.

## Start by establishing the stage

Treat the current authorization as one of these values:

- `sample-preview`: Default when the user has not explicitly approved a later stage. Inspect the source, create or verify the transcript and captions, and build only a 15–45 second 480P/720P Studio sample. Do not build the full timeline or render a final MP4.
- `full-preview`: Use only after the user explicitly confirms the sample direction. Extend the accepted design to the complete low-resolution Studio timeline. Do not render the final MP4.
- `final-render`: Use only after the user explicitly confirms the complete Studio preview and requests final export. Render at the requested resolution and run final media QA.

An earlier approval never implies a later one. Stop at the boundary of the authorized stage and report what the user can review next.

## Inputs and discovery

Resolve, from the request or local context, the source video, Remotion project, optional brand/B-roll/SFX assets, output directory, aspect ratio, final resolution, and publishing platform. Prefer absolute paths. Inspect relevant `AGENTS.md`, `package.json`, project scripts, existing captions, proxies, and compositions before changing anything; do not guess the repository structure or install dependencies that the project already provides.

If an existing transcript, caption file, proxy, or project may belong to another source video, verify its identity and timing before reuse. Ask only when a missing choice or asset would materially change the result.

## Required references

Read [references/workflow.md](references/workflow.md) for every production request.

Read [references/visual-rules.md](references/visual-rules.md) before designing or editing visual layers. Read [references/sound-effects.md](references/sound-effects.md) only when the user requests sound effects or supplies SFX assets.

## Local helpers

Use `scripts/media_preflight.py` to inspect source and output media with `ffprobe`. Use `--decode-scan` for final-delivery validation.

Use `scripts/validate_captions.py` on every generated or reused `.json` and `.srt` caption file. Its default single-line limit is configurable with `--max-chars`.

These helpers are read-only. They do not transcribe, edit, render, or overwrite media.

## Invariants

- Preserve the original spoken-audio track unless the user explicitly requests a replacement.
- Do not add background music or sound effects by default.
- Keep the presenter layer separate from titles, cards, B-roll, icons, captions, and progress UI.
- Drive render-visible animation with Remotion frame timing, not CSS transitions or CSS animation.
- Review motion from frame 0 as continuous playback in Studio; type checks and isolated still frames are necessary but not sufficient.
- Never invent official brand icons, source-specific B-roll, or a claimed “bundled” asset. If an exact proprietary asset—such as the referenced Luffy progress indicator—was not actually supplied, report it as missing and continue without it unless the user says otherwise.
