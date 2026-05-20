import pytest
import os
from turinglab.multi_tape import MultiTapeTuringMachine

MACHINES_DIR = os.path.join(os.path.dirname(__file__), "..", "machines")

def load_machine(name):
    path = os.path.join(MACHINES_DIR, name)
    return MultiTapeTuringMachine.from_yaml(path)

# --- Test Data ---

INVALID_MULTI_TAPE_YAML = """
name: "invalid"
description: "Missing required key"
num_tapes: 2
# Missing other keys
"""

def test_invalid_yaml(tmp_path):
    p = tmp_path / "invalid.yaml"
    p.write_text(INVALID_MULTI_TAPE_YAML, encoding="utf-8")
    with pytest.raises(ValueError) as excinfo:
        MultiTapeTuringMachine.from_yaml(str(p))
    assert "Eksik anahtar" in str(excinfo.value)

class TestThreeTapeAnBnCn:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tm = load_machine("three_tape_anbncn.yaml")

    # --- Kabul Testleri ---
    def test_accept_empty(self):
        """n=0 -> '' -> kabul"""
        result = self.tm.run("", max_steps=100)
        assert result.accepted is True
        assert result.reason == "accept"
        assert result.final_tapes == ["B", "B", "B"]

    def test_accept_one(self):
        """n=1 -> 'abc' -> kabul"""
        result = self.tm.run("abc", max_steps=100)
        assert result.accepted is True
        assert result.reason == "accept"
        assert result.final_tapes[0].startswith("abc")

    def test_accept_two(self):
        """n=2 -> 'aabbcc' -> kabul"""
        result = self.tm.run("aabbcc", max_steps=100)
        assert result.accepted is True
        assert result.reason == "accept"
        assert result.final_tapes[0].startswith("aabbcc")

    def test_accept_three(self):
        """n=3 -> 'aaabbbccc' -> kabul"""
        result = self.tm.run("aaabbbccc", max_steps=100)
        assert result.accepted is True
        assert result.reason == "accept"
        assert result.final_tapes[0].startswith("aaabbbccc")

    # --- Ret Testleri ---
    def test_reject_mismatched_c(self):
        """aabbc -> ret"""
        result = self.tm.run("aabbc", max_steps=100)
        assert result.accepted is False
        assert result.reason == "no_transition"

    def test_reject_mismatched_b(self):
        """abbcc -> ret"""
        result = self.tm.run("abbcc", max_steps=100)
        assert result.accepted is False
        assert result.reason == "no_transition"

    def test_reject_mismatched_a(self):
        """aabcc -> ret"""
        result = self.tm.run("aabcc", max_steps=100)
        assert result.accepted is False
        assert result.reason == "no_transition"

    def test_reject_order_mixed(self):
        """abccba -> ret"""
        result = self.tm.run("abccba", max_steps=100)
        assert result.accepted is False
        assert result.reason == "no_transition"

    def test_reject_single_a(self):
        """a -> ret"""
        result = self.tm.run("a", max_steps=100)
        assert result.accepted is False

    def test_reject_single_b(self):
        """b -> ret"""
        result = self.tm.run("b", max_steps=100)
        assert result.accepted is False

    def test_reject_single_c(self):
        """c -> ret"""
        result = self.tm.run("c", max_steps=100)
        assert result.accepted is False

    # --- Ekstra durumlar ---
    def test_timeout(self):
        """max_steps aşımı testi"""
        result = self.tm.run("aabbcc", max_steps=2)
        assert result.accepted is False
        assert result.reason == "timeout"
        assert result.steps == 2

    def test_verbose_output(self, capsys):
        """verbose=True çıktısını test et"""
        self.tm.run("abc", verbose=True)
        captured = capsys.readouterr()
        assert "Adım 0" in captured.out
        assert "Şerit 1:" in captured.out
        assert "Şerit 2:" in captured.out
        assert "Şerit 3:" in captured.out
        assert "Kabul edildi." in captured.out
