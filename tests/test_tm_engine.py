import pytest
import os
import yaml
from turinglab.tm_engine import TuringMachine, Tape, RunResult

# --- Test Data ---

EVEN_AS_YAML = """
name: "even_as"
description: "Accepts strings with an even number of a's"
states: ["q0", "q1", "q_acc", "q_rej"]
input_alphabet: ["a"]
tape_alphabet: ["a", "B"]
blank: "B"
start_state: "q0"
accept_states: ["q_acc"]
reject_states: ["q_rej"]
transitions:
  - {state: "q0", read: "a", next: "q1", write: "a", move: "R"}
  - {state: "q0", read: "B", next: "q_acc", write: "B", move: "R"}
  - {state: "q1", read: "a", next: "q0", write: "a", move: "R"}
  - {state: "q1", read: "B", next: "q_rej", write: "B", move: "R"}
"""

ENDS_WITH_B_YAML = """
name: "ends_with_b"
description: "Accepts strings that end with 'b'"
states: ["q0", "q1", "q_acc", "q_rej"]
input_alphabet: ["a", "b"]
tape_alphabet: ["a", "b", "B"]
blank: "B"
start_state: "q0"
accept_states: ["q_acc"]
reject_states: ["q_rej"]
transitions:
  - {state: "q0", read: "a", next: "q0", write: "a", move: "R"}
  - {state: "q0", read: "b", next: "q1", write: "b", move: "R"}
  - {state: "q0", read: "B", next: "q_rej", write: "B", move: "R"}
  - {state: "q1", read: "a", next: "q0", write: "a", move: "R"}
  - {state: "q1", read: "b", next: "q1", write: "b", move: "R"}
  - {state: "q1", read: "B", next: "q_acc", write: "B", move: "R"}
"""

REPLACE_0_WITH_1_YAML = """
name: "replace_0_with_1"
description: "Replaces all 0s with 1s"
states: ["q0", "q_acc"]
input_alphabet: ["0", "B"]
tape_alphabet: ["0", "1", "B"]
blank: "B"
start_state: "q0"
accept_states: ["q_acc"]
reject_states: []
transitions:
  - {state: "q0", read: "0", next: "q0", write: "1", move: "R"}
  - {state: "q0", read: "B", next: "q_acc", write: "B", move: "R"}
"""

INFINITE_LOOP_YAML = """
name: "infinite_loop"
description: "A TM that never halts"
states: ["q0"]
input_alphabet: ["B"]
tape_alphabet: ["B"]
blank: "B"
start_state: "q0"
accept_states: ["q_acc"]
reject_states: []
transitions:
  - {state: "q0", read: "B", next: "q0", write: "B", move: "R"}
"""

INVALID_YAML = """
name: "invalid"
# Missing required keys
"""

@pytest.fixture
def temp_yaml(tmp_path):
    def _create_yaml(content, filename="machine.yaml"):
        p = tmp_path / filename
        p.write_text(content, encoding="utf-8")
        return str(p)
    return _create_yaml

# --- Tests ---

def test_even_as_tm(temp_yaml):
    path = temp_yaml(EVEN_AS_YAML)
    tm = TuringMachine.from_yaml(path)
    
    # 5 different inputs
    assert tm.run("").accepted is True
    assert tm.run("a").accepted is False
    assert tm.run("aa").accepted is True
    assert tm.run("aaa").accepted is False
    assert tm.run("aaaa").accepted is True

def test_ends_with_b_tm(temp_yaml):
    path = temp_yaml(ENDS_WITH_B_YAML)
    tm = TuringMachine.from_yaml(path)
    
    # 5 different inputs
    assert tm.run("b").accepted is True
    assert tm.run("ab").accepted is True
    assert tm.run("a").accepted is False
    assert tm.run("ba").accepted is False
    assert tm.run("aaabb").accepted is True

def test_replace_0_with_1_tm(temp_yaml):
    path = temp_yaml(REPLACE_0_WITH_1_YAML)
    tm = TuringMachine.from_yaml(path)
    
    # 5 different inputs
    assert tm.run("0").final_tape.startswith("1")
    assert tm.run("00").final_tape.startswith("11")
    assert tm.run("").final_tape.startswith("B")
    assert tm.run("000").accepted is True
    assert "0" not in tm.run("0000").final_tape.replace("B", "")

def test_timeout(temp_yaml):
    path = temp_yaml(INFINITE_LOOP_YAML)
    tm = TuringMachine.from_yaml(path)
    result = tm.run("", max_steps=10)
    assert result.accepted is False
    assert result.reason == "timeout"
    assert result.steps == 10

def test_invalid_yaml(temp_yaml):
    path = temp_yaml(INVALID_YAML)
    with pytest.raises(ValueError) as excinfo:
        TuringMachine.from_yaml(path)
    # The current implementation raises ValueError with specific message
    assert "Eksik anahtar" in str(excinfo.value)

def test_verbose_output(temp_yaml, capsys):
    path = temp_yaml(EVEN_AS_YAML)
    tm = TuringMachine.from_yaml(path)
    tm.run("aa", verbose=True)
    captured = capsys.readouterr()
    assert "Adım 0" in captured.out
    assert "Durum: q0" in captured.out
    assert "Kabul edildi" in captured.out

def test_tape_movement():
    tape = Tape("abc")
    assert tape.read() == "a"
    tape.move("R")
    assert tape.read() == "b"
    tape.move("L")
    assert tape.read() == "a"
    tape.move("L")
    assert tape.read() == "B" # Blank symbol

def test_tape_write():
    tape = Tape("abc")
    tape.write("x")
    assert tape.read() == "x"
    assert tape.get_raw_content() == "xbc"

def test_no_transition(temp_yaml):
    # A TM with no transitions
    empty_tm_yaml = """
name: "no_trans"
description: "No transitions"
states: ["q0"]
input_alphabet: ["a"]
tape_alphabet: ["a", "B"]
blank: "B"
start_state: "q0"
accept_states: []
reject_states: []
transitions: []
"""
    path = temp_yaml(empty_tm_yaml)
    tm = TuringMachine.from_yaml(path)
    result = tm.run("a")
    assert result.accepted is False
    assert result.reason == "no_transition"
