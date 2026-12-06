---
name: analyze-video-upload-frequency
description: Evaluate the publishing calendar of recent Videos-tab uploads using publication dates and day gaps.
---

# Analyze Video Upload Frequency

Read `normalized/channel-issues/data-for-video-upload-frequency-skill.json`.
The input contains only Videos-tab publication dates, ordered from newest to
oldest, and `gap_days`, whose values describe the days between each adjacent
date. The input is limited to the latest three months by the collector.

Use the dates and gaps to identify the channel's current publishing cadence.
Return exactly one lowercase line beginning with `issue:` or `strength:`.

- If fewer than two dates are supplied, return `issue: insufficient data to evaluate video posting frequency`.
- If the observed gaps show repeated breaks longer than 30 days, return `issue: irregular video posting`.
- If the channel publishes about one video per week, with a typical gap of 5 to 9 days and no repeated break longer than 14 days, return `strength: posting once a week`.
- If the channel publishes about one video per month, with a typical gap of 21 to 45 days, return `strength: posting once a month`.
- If the channel publishes more frequently than once a week and has no repeated break longer than 14 days, return `strength: posting regularly`.
- For another consistent cadence, return `strength: posting regularly`.

Use the median gap when choosing between cadence labels. Do not infer views,
engagement, or content quality. Return one line only.
