from datetime import datetime, timedelta, timezone

import pytest

from incidentdesk import timeutil


def test_parse_utc_reads_z_and_offsets():
    assert timeutil.parse_utc("2026-10-13T19:00:00Z") == datetime(2026, 10, 13, 19, 0, tzinfo=timezone.utc)
    assert timeutil.parse_utc("2026-10-13T14:00:00-05:00") == datetime(2026, 10, 13, 19, 0, tzinfo=timezone.utc)


def test_parse_utc_takes_a_naive_string_as_utc():
    assert timeutil.parse_utc("2026-10-13T19:00:00").tzinfo is not None


def test_now_can_be_pinned(monkeypatch):
    monkeypatch.setenv("INCIDENTDESK_NOW", "2026-10-15T15:00:00Z")
    assert timeutil.now() == datetime(2026, 10, 15, 15, 0, tzinfo=timezone.utc)


def test_local_datetime_handles_daylight_saving():
    before = timeutil.local_datetime(2026, 10, 31, 12, 0)
    after = timeutil.local_datetime(2026, 11, 2, 12, 0)
    assert before.utcoffset().total_seconds() == -5 * 3600
    assert after.utcoffset().total_seconds() == -6 * 3600


@pytest.mark.parametrize("month, day, hour", [(3, 8, 2), (11, 1, 1)])
def test_local_datetime_uses_standard_offset_for_transition_times(month, day, hour):
    local = timeutil.local_datetime(2026, month, day, hour, 30)
    assert local.utcoffset() == timedelta(hours=-6)


@pytest.mark.parametrize(
    "utc_hour, offset",
    [(6, -5), (7, -6)],
)
def test_to_local_distinguishes_repeated_fall_hour(utc_hour, offset):
    instant = datetime(2026, 11, 1, utc_hour, 30, tzinfo=timezone.utc)
    local = timeutil.to_local(instant)
    assert (local.hour, local.minute) == (1, 30)
    assert local.utcoffset() == timedelta(hours=offset)
    assert local.astimezone(timezone.utc) == instant


def test_business_hours():
    assert timeutil.is_business_hours(timeutil.local_datetime(2026, 10, 13, 9, 0))
    assert not timeutil.is_business_hours(timeutil.local_datetime(2026, 10, 13, 18, 0))
    assert not timeutil.is_business_hours(timeutil.local_datetime(2026, 10, 17, 12, 0))
