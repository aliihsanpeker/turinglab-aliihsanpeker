import pytest
import os
from turinglab.ntm import NondeterministicTM

MACHINES_DIR = os.path.join(os.path.dirname(__file__), "..", "machines")

def load_machine(name):
    path = os.path.join(MACHINES_DIR, name)
    return NondeterministicTM.from_yaml(path)

# --- Test Data ---

INVALID_NTM_YAML = """
name: "invalid"
description: "Missing required key"
# Missing transitions and other keys
"""

def test_invalid_yaml(tmp_path):
    p = tmp_path / "invalid.yaml"
    p.write_text(INVALID_NTM_YAML, encoding="utf-8")
    with pytest.raises(ValueError) as excinfo:
        NondeterministicTM.from_yaml(str(p))
    assert "Eksik anahtar" in str(excinfo.value)

class TestNTMSubstring01:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tm = load_machine("ntm_substring_01.yaml")

    # --- Kabul Testleri ---
    def test_accept_exact_match(self):
        """'01' -> kabul"""
        result = self.tm.run("01", max_depth=10, max_branches=5)
        assert result.accepted is True
        assert result.reason == "accept"
        assert len(result.accepting_paths) > 0

    def test_accept_with_leading_zeros(self):
        """'001' -> kabul"""
        result = self.tm.run("001", max_depth=10, max_branches=5)
        assert result.accepted is True
        assert result.reason == "accept"

    def test_accept_with_surrounding_chars(self):
        """'1011' -> kabul"""
        result = self.tm.run("1011", max_depth=10, max_branches=5)
        assert result.accepted is True
        assert result.reason == "accept"

    def test_accept_long_string(self):
        """'1100010' -> kabul"""
        result = self.tm.run("1100010", max_depth=15, max_branches=5)
        assert result.accepted is True
        assert result.reason == "accept"

    # --- Ret Testleri ---
    def test_reject_empty(self):
        """'' -> ret"""
        result = self.tm.run("", max_depth=5, max_branches=5)
        assert result.accepted is False

    def test_reject_only_zeros(self):
        """'000' -> ret"""
        result = self.tm.run("000", max_depth=10, max_branches=5)
        assert result.accepted is False

    def test_reject_only_ones(self):
        """'111' -> ret"""
        result = self.tm.run("111", max_depth=10, max_branches=5)
        assert result.accepted is False

    def test_reject_reversed(self):
        """'10' -> ret"""
        result = self.tm.run("10", max_depth=10, max_branches=5)
        assert result.accepted is False

    # --- Ekstra durumlar ---
    def test_max_depth_exceeded(self):
        """max_depth aşımı testi (kabul yolu olmasına rağmen sığ derinlikte bulamamalı)"""
        result = self.tm.run("0001", max_depth=2, max_branches=5)
        assert result.accepted is False

    def test_verbose_output(self, capsys):
        """verbose=True çıktısını test et"""
        self.tm.run("01", max_depth=5, verbose=True)
        captured = capsys.readouterr()
        assert "Adım" in captured.out
        assert "Durum: q0" in captured.out
        assert "KABUL EDİLDİ" in captured.out
