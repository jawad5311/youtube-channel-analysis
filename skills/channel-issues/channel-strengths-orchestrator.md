# Channel Strengths Orchestrator

Use the completed specialist output files from the current run as the source
of truth. This skill runs after the channel-issues subskills have completed.
Read the first non-empty line from each specialist output in workflow order:

- `performance-analysis-skill-output.md`
- `video-seo-score-output.md`
- `video-description-quality-output.md`
- `analyze-shorts-activity-output.md`
- `thumbnail-analysis-skill-output.md`
- `analyze-playlists-output.md`
- `analyze-community-activity-output.md`
- `analyze-video-upload-frequency-output.md`

Keep only lines beginning with `strength:` (case-insensitive). Ignore every
line beginning with `issue:` and ignore explanatory or scoring lines that do
not begin with either prefix. Preserve the specialist workflow order and keep
each retained line exactly as written.

Write one retained strength per line to:

`<run-root>/skill-outputs/channel-issues/channel-strengths-orchestrator-output.md`

If no specialist reports a strength, write exactly:

`no channel strengths found after analysis`

The output must contain only the classified strength lines or the single
fallback line. Do not add headings, bullets, explanations, or recommendations.
