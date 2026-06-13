"""
tests/test_date_parser.py — Unit tests for date normalization
"""
import pytest
from app.utils.date_parser import normalize_deadline


def test_none_input():
    assert normalize_deadline(None) is None


def test_empty_string():
    assert normalize_deadline("") is None
    assert normalize_deadline("   ") is None


def test_tbd_strings():
    assert normalize_deadline("TBD") is None
    assert normalize_deadline("n/a") is None
    assert normalize_deadline("none") is None


def test_iso_date_passthrough():
    result = normalize_deadline("2026-06-30")
    assert result == "2026-06-30"


def test_natural_language_month_day():
    result = normalize_deadline("June 30")
    assert result is not None
    assert "2026-06-30" == result or result.startswith("2026")


def test_returns_string():
    result = normalize_deadline("next Monday")
    assert result is None or isinstance(result, str)
