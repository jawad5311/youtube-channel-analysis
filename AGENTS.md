# YouTube Channel Analysis Guidelines

When the user asks to run the quick channel analysis skill or analyze a YouTube channel:

1. **Prerequisites & Verification**:
   - Python environment with required packages (`google-api-python-client`, `google-auth`, etc.).
   - `.env` contains a valid `YOUTUBE_API_KEY`.
   - `config/google-sheet-url.txt` contains the Google Sheet URL.
   - `config/google-sheets-token.json` contains Google Sheets OAuth token.

2. **Execution Steps**:
   - **Step 1: Preparation / Data Collection**:
     Run `python orchestrator.py "<channel_reference>"`
     Wait for completion. Confirm `<run-root>`, manifest, normalized inputs, banner, and thumbnails are present.
     Do not treat `Status: ready for Codex skills` as completion.
   - **Step 2: Specialist Skills Execution**:
     Follow instructions in `skills/` for each analysis area and write results to `<run-root>/skill-outputs/`:
     - Channel Categorization: `skills/youtube-channel-categorization.md` -> `<run-root>/skill-outputs/channel-categorization-output.md`
     - Niche Analysis: `skills/find-channel-niches.md` -> `<run-root>/skill-outputs/channel-niche-search-output.md`
     - Channel Issues Subskills:
       - Performance: `skills/channel-issues/performance-analysis-skill.md` -> `<run-root>/skill-outputs/channel-issues/performance-analysis-skill-output.md`
       - Video SEO: `skills/channel-issues/video-seo-score.md` -> `<run-root>/skill-outputs/channel-issues/video-seo-score-output.md`
       - Description Quality: (if SEO was `no issue in video seo`) `skills/channel-issues/video-description-quality.md` -> `<run-root>/skill-outputs/channel-issues/video-description-quality-output.md`
       - Shorts: `skills/channel-issues/analyze-shorts-activity.md` -> `<run-root>/skill-outputs/channel-issues/analyze-shorts-activity-output.md`
       - Thumbnails: `skills/channel-issues/thumbnail-analysis-skill.md` -> `<run-root>/skill-outputs/channel-issues/thumbnail-analysis-skill-output.md`
       - Playlists: `skills/channel-issues/analyze-playlists.md` -> `<run-root>/skill-outputs/channel-issues/analyze-playlists-output.md`
       - Community: `skills/channel-issues/analyze-community-activity.md` -> `<run-root>/skill-outputs/channel-issues/analyze-community-activity-output.md`
      - Video upload frequency: `skills/channel-issues/analyze-video-upload-frequency.md` -> `<run-root>/skill-outputs/channel-issues/analyze-video-upload-frequency-output.md`
       - Combine issues in `skills/channel-issues/channel-issues-orchestrator.md` -> `<run-root>/skill-outputs/channel-issues/channel-issues-orchestrator-output.md`
      - Combine strengths in `skills/channel-issues/channel-strengths-orchestrator.md` -> `<run-root>/skill-outputs/channel-issues/channel-strengths-orchestrator-output.md`
     - For each skill executed, output status line: `skill status: <skill name> - executed successfully`
   - **Step 3: Google Sheets Update**:
     Run:
     ```powershell
     python -m src.integrations.google_sheet_update --run-dir "<run-root>" --channel-url "<canonical-channel-url>"
     ```
     Verify `<run-root>/sheet-export-status.json` confirms update.
   - **Step 4: Report Final Result**:
     Format output exactly as:
     ```text
     channel name:
     <channel name>

     channel url:
     <canonical channel URL>

     channel category:
     <Business, Healthcare, Education, or Creator>

     current subscribers:
     <subscriber count>

     niche:
     <niche result>

     country:
     <full country name, except use UK for the United Kingdom>

     channel issues:
     <channel issues result>
     ```

## API usage limits

Follow the project ceilings in `docs/api-limits.md` for Google Sheets, GoHighLevel, YouTube Data API, and any future API integrations. Treat those ceilings as hard maximums, keep a 20% safety margin below provider limits, batch requests where possible, and use exponential backoff for rate-limit and transient errors.
