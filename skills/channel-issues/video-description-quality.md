---
name: video-description-quality
description: Review each video description, record its issues, and return either recurring issues or a strength.
---

# Video Description Quality

Read every provided video and inspect its description individually. Record all matching issues for each video internally before producing the final result.

Use the issue checks in this order.

1. If the video is longer than 8 minutes and has no recognizable chapters or timestamps, record: timestamps are missing
2. Compare the provided video tags with the description.
   - If no provided video tags or keywords appear naturally in the description, record: no keywords added in description
   - If only a small minority of the provided tags or keywords appear naturally in the description, record: very less keywords in description
   - Treat fewer than 20 percent of the provided tags or fewer than three relevant tags, when tags are available, as very less keywords
3. If the description has no clear call to action, record: no cta in the description
4. If the description has no relevant external, website, or social links, record: social or related links missing
5. Check hashtags.
   - No hashtags: no hashtags in description
   - One or two hashtags: very less hashtags
   - Seven or more hashtags: too many hashtags
6. If the opening line is generic, weak, or not engaging, record: starts from a boring line

After reviewing every video, count how many distinct videos have each issue. An issue is recurring when it appears in at least two videos. Rank recurring issues by their video counts, highest first; break ties using the issue-check order above. Return the two or three most recurring issues, up to three. If only one issue recurs, return that one; do not invent issues to fill the list. If no issue recurs, return exactly: no recurring issues in video descriptions. If fewer than two videos are provided, return exactly: insufficient data to evaluate recurring description issues.

Return one lowercase line with the selected issues separated by comma and one space. When one or more issues recur, begin the line with `issue: `. If no issue recurs, return exactly `strength: video descriptions look good`. If fewer than two videos are provided, return exactly `issue: insufficient data to evaluate recurring description issues`. Do not include counts, explanations, video titles, headings, recommendations, or per-video details. Every output must begin with either `issue:` or `strength:`. Keep the per-video issue records internal to the review.
