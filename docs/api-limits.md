# API usage limits

The limits in this file are the project's operating ceilings. They are set to 80% of the documented default quota or rate limit, leaving a 20% safety margin. Code and workflow instructions must treat these ceilings as the maximum allowed usage. Do not raise them without reviewing the current provider documentation and updating this file.

## Google Sheets API

- Maximum combined read and write requests: **48 requests per minute per user**.
- Maximum concurrency for requests against one spreadsheet: **1 request every 1.25 seconds**.
- Prefer `batchUpdate` or a values batch request when several cells can be changed together.
- On `429`, `403` rate-limit errors, or transient `5xx` responses, use truncated exponential backoff with jitter.
- Keep request payloads below **1.6 MB** where practical.

Reference: [Google Sheets API usage limits](https://developers.google.com/workspace/sheets/api/limits)

## GoHighLevel API

- Maximum burst: **80 requests per 10-second window per location**.
- Maximum daily usage: **160,000 requests per 24-hour window per location**.
- Read the `X-RateLimit-*` response headers and pause before the project ceiling is reached.
- On `429`, wait for the provider-reported burst or daily reset interval before retrying.
- Share one limiter across all workers using the same location and private integration token.

Reference: [HighLevel API rate limits](https://marketplace.gohighlevel.com/docs/other/rate-limits/index.html)

## YouTube Data API

- Maximum combined quota usage: **8,000 quota units per day per Google Cloud project**.
- Maximum `search.list` calls: **80 calls per day**.
- Track quota cost by API method. A request that fails can still consume quota.
- Prefer channel and resource lookups that cost fewer quota units over repeated searches.
- Stop the run when the project ceiling would be exceeded and record the reason in the run status.

Reference: [YouTube Data API quota](https://developers.google.com/youtube/data/getting-started)

## General behavior

- Count retries against the project ceiling.
- Batch independent work where the provider counts a batch as one request.
- Never run parallel workers that each maintain an independent counter for the same provider quota.
- Record provider, operation, request count, retry count, and rate-limit errors in the run status when available.
- Treat provider response headers and the current official documentation as authoritative if the applied quota differs from these defaults.
