"""Pure helpers for setup's "Publish UC Skills" cell (no SDK calls).

`finalize_skill` is unreliable (checked 2026-12-23 on fevm-hls-fde): it often answers
`DeadlineExceeded: Storage timeout` after its 5 s server deadline, sometimes a dropped connection
(`ChunkedEncodingError`), and a call that reported the error can still commit: the skill's
`finalize_time` moved to the failed call's time and became visible a few seconds later. So setup

* uploads only files whose content changed,
* skips finalize when nothing changed and the skill was finalized after every file's last change
  (`finalize_needed`), and
* after a failed finalize, reads `finalize_time` again and counts the call as done when it moved
  to or past the call's start (`finalized_since`) before it retries.
"""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# Seconds to wait before each retry of finalize (6 tries, about 2 minutes at most).
FINALIZE_WAITS = (5, 10, 20, 30, 45)
# Seconds to wait after a failed finalize before reading finalize_time (a committed call shows
# up a few seconds late).
FINALIZE_SETTLE = 8
# Clock skew allowed between this machine and the service when comparing times.
CLOCK_SKEW = 2.0


def to_epoch(value):
    """Seconds since the epoch for a Skill time (RFC 3339, nanoseconds allowed, as `as_dict()`
    returns it), a Files API `last_modified` (RFC 1123), a datetime, a number, or an object with
    `seconds` / `nanos` (protobuf Timestamp). None when empty or unreadable."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, datetime):
        return (value if value.tzinfo else value.replace(tzinfo=timezone.utc)).timestamp()
    if hasattr(value, "seconds"):
        return float(value.seconds) + float(getattr(value, "nanos", 0) or 0) / 1e9
    text = str(value).strip()
    if text[:4].isdigit() and "T" in text:
        main, _, frac = text.rstrip("Z").partition(".")
        offset = ""
        for sign in ("+", "-"):
            if sign in frac:
                frac, _, rest = frac.partition(sign)
                offset = sign + rest
        if not frac and len(main) > 19:
            main, offset = main[:19], main[19:]
        try:
            dt = datetime.fromisoformat(main + (offset or "+00:00"))
        except ValueError:
            return None
        return dt.timestamp() + (float("0." + frac) if frac.isdigit() else 0.0)
    try:
        return parsedate_to_datetime(text).timestamp()
    except (TypeError, ValueError):
        return None


def finalize_needed(uploaded: int, finalize_time, file_times) -> bool:
    """True unless nothing was uploaded and the skill was finalized at or after the last change
    of every one of its files. Unknown times (never finalized, missing metadata) mean True."""
    if uploaded:
        return True
    fin = to_epoch(finalize_time)
    times = [to_epoch(t) for t in (file_times or [])]
    if fin is None or not times or any(t is None for t in times):
        return True
    return fin + CLOCK_SKEW < max(times)


def finalized_since(finalize_time, started_at) -> bool:
    """True when `finalize_time` is at or after `started_at` (epoch seconds), allowing clock skew."""
    fin = to_epoch(finalize_time)
    return fin is not None and started_at is not None and fin + CLOCK_SKEW >= started_at
