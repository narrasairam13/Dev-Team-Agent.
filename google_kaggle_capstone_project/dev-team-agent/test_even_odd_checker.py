
import pytest
from even_odd_checker import is_even_or_odd

def test_positive_even_numbers():
    assert is_even_or_odd(2) == "Even"
    assert is_even_or_odd(10) == "Even"

def test_positive_odd_numbers():
    assert is_even_or_odd(1) == "Odd"
    assert is_even_or_odd(7) == "Odd"

def test_zero():
    assert is_even_or_odd(0) == "Even"

def test_negative_even_numbers():
    assert is_even_or_odd(-2) == "Even"
    assert is_even_or_odd(-4) == "Even"

def test_negative_odd_numbers():
    assert is_even_or_odd(-1) == "Odd"
    assert is_even_or_odd(-3) == "Odd"
