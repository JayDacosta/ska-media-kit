# SKAvsTheWorld media kit

[Fourthwall](https://skavstheworld.com/pages/media-kit) embeds [GitHub Pages](https://jaydacosta.github.io/ska-media-kit/) using Fourthwall.txt. The widget adjusts its height for expanded panels. The source files here are public. Only index.html is deployed as the Pages artifact.

## Weekly refresh

GitHub Actions runs Mondays at 10 a.m. America/New_York, on changes to main and on manual dispatch. Check [runs](https://github.com/JayDacosta/ska-media-kit/actions) for errors. GitHub may queue scheduled runs. Run python3 -m unittest and python3 build.py to check a local copy. The Python standard library is sufficient on a Linux runner.

- The public [TwitchTracker API](https://twitchtracker.com/api) supplies a rolling 30-day Twitch summary. DecAPI supplies the public follower count. Source windows can differ from the dated creator dashboard comparison.
- The initial Twitch and TikTok LIVE figures cover Nov 25 through Dec 24, 2026, as displayed by each dashboard. TikTok daily averages are weighted by duration in the official Activity CSV and rounded. TikTok duration is omitted because the displayed total and CSV total differ. These independent averages cannot be added to establish simultaneous viewership.
- The YouTube and TikTok LIVE demographics are platform-specific. Rounding and reporting thresholds can affect totals. The age charts use a common baseline within each platform.
- A dated value remains unchanged when its source cannot be verified. Stored profile counts and reports without configured sources are snapshots. Do not assume every metric refreshed because a build passed.

## Optional sources

Configure [Actions secrets](https://github.com/JayDacosta/ska-media-kit/settings/secrets/actions) only for approved read-only integrations. Never commit tokens, private URLs, session cookies, stream keys or raw reports. Limit repository write access to trusted maintainers who can change workflows. The job runs on main only. It does not handle pull requests.

For Google OAuth use YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN for Ska’s channel with the YouTube Analytics and YouTube Data APIs enabled and yt-analytics.readonly and youtube.readonly scopes. The job checks the channel ID and a full 30 days ending four days before the run. A vidIQ connection inside ChatGPT does not grant this runner access.

REPORT_URL accepts a private HTTPS JSON endpoint and REPORT_TOKEN an optional read-only bearer token. It is an adapter contract, not a built-in TikTok endpoint. The response must identify creator as skavstheworld. Optional followers maps Twitch, YouTube, Kick, TikTok, Instagram or X to integer counts with an ISO asof date. This endpoint can provide counts without live data.

For combined CCV the response also needs start and end ISO dates spanning 30 inclusive UTC days and an ordered intervals list. Each interval has integer Unix seconds from (inclusive) and to (exclusive) and four keys Twitch, YouTube, TikTok and Kick. Each value is the average CCV over that same interval or the string offline for confirmed downtime. Split at changes in broadcast state. Missing observations are not zero. Coverage must be continuous from midnight on start through midnight after end. Only periods with all four live contribute to the headline. Sum their simultaneous viewer counts weighted by seconds and divide by shared seconds. No user-level deduplication is possible. See test_report.py for synthetic examples. No single-platform peak is summed into a combined peak.
