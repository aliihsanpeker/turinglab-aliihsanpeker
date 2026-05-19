import pytest
import os
from turinglab.tm_engine import TuringMachine

# --- Yardımcı ---
MACHINES_DIR = os.path.join(os.path.dirname(__file__), "..", "machines")

def load_machine(name):
    path = os.path.join(MACHINES_DIR, name)
    return TuringMachine.from_yaml(path)

def get_binary_output(final_tape):
    """Şeritten # sonrasındaki binary çıktıyı alır (LSB-first → normal binary)."""
    if "#" not in final_tape:
        return ""
    binary_lsb = final_tape.split("#")[1].rstrip("B")
    return binary_lsb[::-1]  # LSB-first → MSB-first


# ============================================================
# TM-1: Unary → Binary Çevirici
# ============================================================

class TestUnaryToBinary:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tm = load_machine("unary_to_binary.yaml")

    # --- Kabul testleri ---
    def test_accept_three(self):
        """111 (3) → binary 11"""
        result = self.tm.run("111", max_steps=500)
        assert result.accepted is True
        assert get_binary_output(result.final_tape) == "11"

    def test_accept_five(self):
        """11111 (5) → binary 101"""
        result = self.tm.run("11111", max_steps=500)
        assert result.accepted is True
        assert get_binary_output(result.final_tape) == "101"

    # --- Ret testleri (geçersiz girdi → no_transition) ---
    def test_reject_invalid_symbol_a(self):
        """'a' geçersiz sembol → no_transition ile durur"""
        result = self.tm.run("a", max_steps=500)
        assert result.accepted is False

    def test_reject_invalid_symbol_mixed(self):
        """'110' geçersiz (0 input_alphabet'te yok) → no_transition"""
        result = self.tm.run("110", max_steps=500)
        assert result.accepted is False

    # --- Kenar durum ---
    def test_edge_empty_input(self):
        """Boş girdi (0) → binary '0'"""
        result = self.tm.run("", max_steps=500)
        assert result.accepted is True
        assert get_binary_output(result.final_tape) == "0"

    # --- Ek doğrulama testleri ---
    def test_single_one(self):
        """1 (1) → binary 1"""
        result = self.tm.run("1", max_steps=500)
        assert result.accepted is True
        assert get_binary_output(result.final_tape) == "1"

    def test_power_of_two(self):
        """11111111 (8) → binary 1000"""
        result = self.tm.run("11111111", max_steps=5000)
        assert result.accepted is True
        assert get_binary_output(result.final_tape) == "1000"


# ============================================================
# TM-2: İki İkili Sayıyı Karşılaştıran TM
# ============================================================

class TestBinaryCompare:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tm = load_machine("binary_compare.yaml")

    # --- Kabul testleri ---
    def test_accept_greater(self):
        """1100 (12) > 1011 (11) -> kabul"""
        result = self.tm.run("1100#1011", max_steps=1000)
        assert result.accepted is True

    def test_accept_different_length(self):
        """101 (5) > 10 (2) -> kabul"""
        result = self.tm.run("101#10", max_steps=1000)
        assert result.accepted is True

    # --- Ret testleri ---
    def test_reject_equal(self):
        """101 (5) > 101 (5) -> ret"""
        result = self.tm.run("101#101", max_steps=1000)
        assert result.accepted is False

    def test_reject_less(self):
        """1011 (11) > 1100 (12) -> ret"""
        result = self.tm.run("1011#1100", max_steps=1000)
        assert result.accepted is False

    # --- Kenar durum testleri ---
    def test_edge_leading_zeros(self):
        """0010 (2) > 01 (1) -> kabul"""
        result = self.tm.run("0010#01", max_steps=1000)
        assert result.accepted is True

    def test_edge_empty_b(self):
        """1 (1) > (0) -> kabul"""
        result = self.tm.run("1#", max_steps=1000)
        assert result.accepted is True

    def test_reject_invalid_input(self):
        """Geçersiz karakter -> ret"""
        result = self.tm.run("1a#0", max_steps=1000)
        assert result.accepted is False


# ============================================================
# TM-3: Dizgi Kopyalayıcı
# ============================================================

class TestStringCopy:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tm = load_machine("string_copy.yaml")

    # --- Kabul testleri ---
    def test_accept_abba(self):
        """abba -> abba#abba"""
        result = self.tm.run("abba", max_steps=1000)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "abba#abba"

    def test_accept_ab(self):
        """ab -> ab#ab"""
        result = self.tm.run("ab", max_steps=1000)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "ab#ab"

    # --- Ret testleri ---
    def test_reject_invalid_symbol_c(self):
        """'c' girdi alfabesinde yok -> ret"""
        result = self.tm.run("abbac", max_steps=1000)
        assert result.accepted is False

    def test_reject_mixed_invalid(self):
        """'aba1b' geçersiz karakter -> ret"""
        result = self.tm.run("aba1b", max_steps=1000)
        assert result.accepted is False

    # --- Kenar durum testleri ---
    def test_edge_empty_input(self):
        """Boş girdi -> #"""
        result = self.tm.run("", max_steps=1000)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "#"


# ============================================================
# TM-4: Öğrenci Seçimi (Parantez Kontrolü)
# ============================================================

class TestStudentChoice:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tm = load_machine("student_choice.yaml")

    # --- Kabul testleri ---
    def test_accept_simple_balanced(self):
        """() -> kabul"""
        result = self.tm.run("()", max_steps=100)
        assert result.accepted is True

    def test_accept_nested_balanced(self):
        """(()()) -> kabul"""
        result = self.tm.run("(()())", max_steps=500)
        assert result.accepted is True

    # --- Ret testleri ---
    def test_reject_unbalanced_right(self):
        """()) -> ret"""
        result = self.tm.run("())", max_steps=100)
        assert result.accepted is False

    def test_reject_unbalanced_left(self):
        """(() -> ret"""
        result = self.tm.run("(()", max_steps=100)
        assert result.accepted is False

    def test_reject_mismatched_order(self):
        """)( -> ret"""
        result = self.tm.run(")(", max_steps=100)
        assert result.accepted is False

    # --- Kenar durum testleri ---
    def test_edge_empty_input(self):
        """Boş girdi -> kabul"""
        result = self.tm.run("", max_steps=100)
        assert result.accepted is True

    def test_reject_invalid_symbols(self):
        """Geçersiz sembol (örn: (a)) -> ret"""
        result = self.tm.run("(a)", max_steps=100)
        assert result.accepted is False



