---
applyTo: "incident-desk/**/*.py"
---

# Moving from pytz to zoneinfo (#24)

- In every Python file you change, replace pytz with zoneinfo: `ZoneInfo("America/Chicago")` instead of `pytz.timezone("America/Chicago")`, `timezone.utc` instead of `pytz.utc`.
- `tz.localize(dt)` becomes `dt.replace(tzinfo=tz)`, and `tz.normalize(...)` is dropped.
- remove `import pytz` when the file no longer uses it.
- Behaviour stays the same, daylight saving time included.
