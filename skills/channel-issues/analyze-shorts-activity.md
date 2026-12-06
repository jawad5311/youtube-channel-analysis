---
name: analyze-shorts-activity
description: Evaluate Shorts publishing frequency, recency, and schedule regularity from publication dates and upload gaps, then return either an issue or a strength.
---

# Analyze Shorts Activity

Read `total_shorts`, `analysis_date`, `latest_short_published`, the formatted `publishedAt` values, and the ordered `shorts_gap` array. Use `first_short_published` only as a legacy alias when `latest_short_published` is absent. Evaluate the conditions from top to bottom and stop at the first matching condition. Recency always takes precedence over posting frequency and schedule regularity. The first Shorts record and first `shorts_gap` value represent the most recent Short. Return exactly one lowercase line beginning with either `issue:` or `strength:`.

## Condition order

If `shorts_tab_status` is `not_visible`, return exactly `issue: not creating shorts - missing a huge potential`.

Before applying the conditions, check `shorts_status`. If it is `unavailable`, `not_requested`, or missing, return `issue: insufficient data to evaluate shorts activity`. If it is `no_visible_shorts`, return `issue: not creating shorts - missing a huge potential`. Only use records from a successfully collected Shorts tab. The returned sample is not the channel's total number of Shorts: when `total_shorts` is unknown, skip rules that require a verified total.

1. If no Shorts are provided, return:
   issue: not creating shorts - missing a huge potential

2. If the most recent Short was published one or more years ago, return:
   issue: published shorts x years ago - no current activity

   Replace x with the completed whole number of years.

3. If the most recent Short was published at least one completed month ago but less than one completed year ago, return:
   issue: last short uploaded x month ago - no current activity

   Replace x with the completed whole number of months. Use months for the wording even when x is greater than one.

4. If the channel has around 20 or fewer total Shorts and the latest was published at least two completed weeks ago, return:
   issue: last short uploaded x weeks ago - limited activity

   Replace x with the number of completed weeks since the latest Short. The month and year inactivity rules above take precedence.

5. If the channel has fewer than 10 total Shorts and any observed gap is at least 5 days, return:
   issue: only x shorts published - limited activity

   Replace x with the verified total number of Shorts. Include the gap between the latest Short and the analysis date, as well as gaps between uploads. Do not use the size of a truncated sample as the total.

6. Evaluate all upload gaps, current-month activity, and weekly activity. Treat the schedule as irregular when the gaps show a break of more than 7 days, or repeated gaps of 5 or more days that make the weekly schedule inconsistent. Also treat a channel as irregular when it was active in the earlier observed history but has published only one or two Shorts during the current calendar month or the most recent 30-day period. In that case, return:
   issue: irregular shorts posting - no content calendar

7. If the channel posts about one Short per week and the posting days are regular, return:
   issue: posting 1 short a week - needs improvement

8. If the channel posts about one Short per week but the posting days are irregular, return:
   issue: irregular shorts posting - only 1 per week

9. If the channel posts about two Shorts per week and the posting days are regular, return:
   issue: posting 2 shorts a week - needs improvement

10. If the channel posts about two Shorts per week but the posting days are irregular, return:
   issue: irregular shorts posting - only 2 per week

11. If the channel posts around three or more Shorts per week then return:
   strength: regular shorts posting

## Frequency and regularity

Use all provided gaps and publication dates. Count Shorts per calendar week and inspect the variation between upload gaps. The first record is the latest Short and its gap is the rounded number of days since the analysis date. Each following gap is the rounded number of days since the previous Short.

A regular schedule has similar posting intervals and no repeated empty weeks. A weekly frequency with inconsistent days or long gaps is irregular. Do not use an average that hides an empty week or a long interruption.

Use the supplied gap values when available. Calculate from publication timestamps only when gap values are missing.

For recency, compare the latest publication date with the analysis date and count completed calendar months or years.

## Output

Return only one lowercase classified line in the matching format, including the specified count when required. Do not add explanations, headings, or recommendations.


