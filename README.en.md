# Remotion Talking-Head Production

[简体中文](README.md) · **English** · [Project details](https://a279679426.github.io/en/remotion-talking-head-production.html)

## How can I check SRT timing against a clip before rendering it in Remotion?

Inspect media and captions first, then review a short sample before spending time on a full preview and final render.

```mermaid
flowchart LR
  A["Media check"] --> B["Captions"] --> C["Sample"] --> D["Full preview"] --> E["Render"]
```

## Quick start

Install Python 3, FFmpeg and ffprobe. Replace the example paths with your own video and SRT captions.

```sh
python3 scripts/media_preflight.py input.mp4 --pretty
python3 scripts/validate_captions.py captions.srt
```

Review duration and audio tracks, then check caption overlaps and line length. Use a short captioned sample to verify type size, occlusion and timing.

## Usage notes

Checked two scripts with a one-second test clip and one SRT cue.

These scripts run inspections. Rendering needs a separate Remotion project and source footage. Add `--decode-scan` for a slower full decode check.

## Files and resources

[SKILL.md](SKILL.md) · [scripts/media_preflight.py](scripts/media_preflight.py) · [scripts/validate_captions.py](scripts/validate_captions.py) · [references/workflow.md](references/workflow.md)
