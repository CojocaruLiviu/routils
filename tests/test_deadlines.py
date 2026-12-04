import datetime as dt

import pytest

from routils.deadlines import add_months, legal_deadline

D = dt.date


@pytest.mark.parametrize(
    ("start", "months", "end"),
    [
        (D(2026, 1, 31), 1, D(2026, 2, 28)),
        (D(2028, 1, 31), 1, D(2028, 2, 29)),
        (D(2026, 3, 31), -1, D(2026, 2, 28)),
        (D(2026, 11, 15), 2, D(2027, 1, 15)),
        (D(2026, 12, 4), 0, D(2026, 12, 4)),
        (D(2026, 12, 4), -12, D(2025, 12, 4)),
    ],
)
def test_add_months(start, months, end):
    assert add_months(start, months) == end


def test_add_months_type():
    with pytest.raises(TypeError):
        add_months(D(2026, 1, 1), 1.0)


@pytest.mark.parametrize(
    ("start", "kwargs", "end"),
    [
        (D(2026, 12, 1), {"days": 1}, D(2026, 12, 2)),
        (D(2026, 12, 4), {"days": 3}, D(2026, 12, 7)),  # Monday
        (D(2026, 12, 4), {"days": 1}, D(2026, 12, 7)),  # Saturday -> Monday
        (D(2026, 12, 4), {"days": 15}, D(2026, 12, 21)),
        (D(2026, 12, 4), {"days": 10, "procedural": True}, D(2026, 12, 15)),
        (D(2026, 12, 20), {"days": 5}, D(2026, 12, 28)),  # Christmas
        (D(2026, 12, 20), {"days": 5, "country": "MD"}, D(2026, 12, 28)),  # MD: 25 Dec is a holiday too
        (D(2026, 11, 20), {"days": 10}, D(2026, 12, 2)),  # 30 Nov, 1 Dec
        (D(2026, 11, 20), {"days": 10, "country": "MD"}, D(2026, 11, 30)),
        (D(2026, 1, 31), {"months": 1}, D(2026, 3, 2)),  # 28 Feb is a Saturday
        (D(2026, 1, 15), {"months": 1, "days": 2}, D(2026, 2, 17)),
    ],
)
def test_legal_deadline(start, kwargs, end):
    assert legal_deadline(start, **kwargs) == end


@pytest.mark.parametrize(
    ("kwargs", "error"),
    [({}, ValueError), ({"days": -1}, ValueError), ({"months": -1}, ValueError), ({"days": 1.5}, TypeError), ({"months": True}, TypeError)],
)
def test_legal_deadline_errors(kwargs, error):
    with pytest.raises(error):
        legal_deadline(D(2026, 1, 1), **kwargs)
