import pytest

from ngrr.values import knob_to_clock, parse_clock, parse_value


@pytest.mark.parametrize("raw,expected", [
    (0.45, "0.450000"), ("45%", "0.450000"), ("noon", "0.500000"), ("12:00", "0.500000"),
    ("7:00", "0.000000"), ("5:00", "1.000000"), ("2 o'clock", "0.700000"), ("2:30", "0.750000"),
    ("9:00", "0.200000"), ("max", "1.000000"), ("min", "0.000000"), (1, "1.000000"),
])
def test_knob_values(raw, expected):
    assert parse_value(raw, "0.123000", "x") == expected


@pytest.mark.parametrize("raw,expected", [(1, "1"), (True, "1"), (False, "0"), ("on", "1"),
                                          ("off", "0"), (5, "5"), (2.0, "2")])
def test_switch_values(raw, expected):
    assert parse_value(raw, "0", "x") == expected


@pytest.mark.parametrize("raw,stored", [(1.5, "0"), (1.2, "0.5"), ("150%", "0.5"), ("6:00", "0.5"),
                                        ("loud", "0.5"), ("2", "0.5")])
def test_bad_values(raw, stored):
    with pytest.raises(ValueError):
        parse_value(raw, stored, "x")


def test_clock_round_trip():
    for v in (0, 0.2, 0.5, 0.75, 1):
        assert parse_clock(knob_to_clock(v)) == pytest.approx(v)
    assert knob_to_clock(0.5) == "12:00"
    assert knob_to_clock(1.0) == "5:00"
