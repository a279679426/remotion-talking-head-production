# Visual and Remotion rules

## Default composition

For ordinary presenter shots, keep a stable three-zone layout:

- Left: main title, subtitle, current section, or core conclusion.
- Center: presenter.
- Right: cards, steps, software, data, process, or related components.

Do not swap sides merely for variety. Titles, cards, captions, charts, B-roll, and icons must not cover the presenter's face. Move or scale the visual component first when a conflict occurs.

For a necessary full-screen website, application recording, or B-roll moment, shrink the presenter into a safe corner and restore the three-zone layout afterward.

## First 5–8 seconds

Create an early result-oriented progression rather than a static presenter plus subtitles. Reveal only as the spoken content supports it:

1. Establish the topic with the main title.
2. Introduce a relevant brand card or software icon.
3. Show the promised result, central number, or capability.
4. Trigger a synchronized change in the right-side component.
5. Demonstrate the capability through progress, numeric growth, or comparison.
6. Transition naturally into the body.

Avoid decorative animation unrelated to the spoken point.

## Speech-synchronized behavior

- Software mention: reveal the verified official icon and readable name together.
- Step mention: reveal, highlight, advance, or complete that step.
- Number mention: animate from an appropriate initial value to the target on the corresponding word or phrase.
- Upload/process/render/export mention: show a semantically matching state change.
- Comparison: reveal sides in stages and emphasize the difference.
- Completion: show a confirmation, completed progress state, or result card.

Do not pre-display every component or leave information cards static for long passages.

## Brands, numbers, and progress UI

- Use an official brand icon plus the product name when the icon can be verified. Never use emoji or a generic glyph as an official logo. If the icon cannot be verified or supplied, report the gap rather than inventing it.
- Make the primary numeric value roughly 1.6–2.4 times the body-text size. Separate the main number, unit, and explanatory label. Drive actual growth or rolling values with frame-based animation aligned to speech.
- The source guide mentions an exact Luffy progress-bar asset but does not include it. Do not claim this skill bundles that asset and do not redraw a substitute as if it were exact. Use it only when the user supplies the real asset or an existing project already contains a verified copy.

## Captions

- Preserve the original Chinese speech.
- Use one-line cinematic captions, split by complete sentence or natural half-sentence.
- Do not show a new caption before the prior caption ends.
- Do not use karaoke-style word-by-word bouncing unless the user explicitly changes the brief.
- Keep captions clear of faces, primary numbers, and critical components.
- Match product names, English words, and numbers to the audio.

## B-roll

- Choose footage or UI that directly matches the current spoken content.
- Prefer real product sites, authentic operation recordings, user-provided assets, or project-built explanatory components.
- Enter on the corresponding speech and exit promptly after the point is complete.
- Do not recycle unrelated B-roll from another video or leave a single shot running without purpose.
- When accurate footage is unavailable, prefer an honest information component over irrelevant filler.

## Default palette

Unless the user or project has an established visual system, use a restrained dark frosted-glass technology palette:

- Background: `#0D0F12`
- Cyan: `#52E5FF`
- Magenta: `#FF4FC8`
- Warm yellow: `#FFD84A`
- Supporting green: `#6EF2B2`

Maintain legible hierarchy and avoid a generic slide-deck look.

## Remotion implementation

- Drive animation with `useCurrentFrame()`, `interpolate()`, `spring()`, and explicit frame ranges.
- Do not rely on CSS transitions, CSS keyframe animations, or Tailwind animation utilities for rendered motion.
- Place static assets in the project's established public/static asset location and reference them with `staticFile()` when appropriate.
- Separate `PresenterLayer` (source video and original audio) from `VisualLayers` (titles, cards, B-roll, captions, icons, and progress UI), or use equivalent clearly separated components.
- Share timing data between low-resolution preview and final compositions.
- After edits, run existing lint/typecheck commands, inspect critical frames, and play from frame 0 continuously in Studio.
