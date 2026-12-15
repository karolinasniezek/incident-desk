# Instructions for Copilot in incidentdesk

- Every change that user can notice adds one line to CHANGeLOG.md
  under "## Unreleased", in plain words for on-call enginners.

## Moving from pytz to zoneinfo (#24)

- in every Python file you change, replace pytz with zoneinfo: `ZoneInfo("America/Chicago")` instead of `pytz.timezone("America/Chicago")`, `timezone.utc` instead of `pytz.utc`.
- `tz.localize(dt)` becomes `dt.replace(tzinfo=tz)`, and `tz.normalize(...)` is dropped.
- remove `import pytz` when the file no longer uses it.
- Behaviour stays the same, daylight saving time included.
