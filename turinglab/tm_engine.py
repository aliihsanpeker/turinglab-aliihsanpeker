import yaml
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class Configuration:
    state: str
    tape: str
    head_position: int

@dataclass
class RunResult:
    accepted: bool
    reason: str
    final_tape: str
    steps: int
    history: List[Configuration]

class Tape:
    def __init__(self, input_string: str, blank_symbol: str = "B"):
        self.blank_symbol = blank_symbol
        if input_string:
            self.content = list(input_string)
        else:
            self.content = [blank_symbol]
        self.head_position = 0

    def read(self) -> str:
        if self.head_position < 0:
            return self.blank_symbol
        if self.head_position >= len(self.content):
            return self.blank_symbol
        return self.content[self.head_position]

    def write(self, symbol: str):
        if self.head_position < 0:
            diff = -self.head_position
            self.content = [self.blank_symbol] * diff + self.content
            self.head_position = 0
            
        if self.head_position >= len(self.content):
            self.content.extend([self.blank_symbol] * (self.head_position - len(self.content) + 1))
        self.content[self.head_position] = symbol

    def move(self, direction: str):
        if direction == 'R':
            self.head_position += 1
        elif direction == 'L':
            self.head_position -= 1
            if self.head_position < 0:
                self.content.insert(0, self.blank_symbol)
                self.head_position = 0

    def __str__(self) -> str:
        res = []
        for i in range(max(len(self.content), self.head_position + 1)):
            sym = self.content[i] if i < len(self.content) else self.blank_symbol
            if i == self.head_position:
                res.append(f"[{sym}]")
            else:
                res.append(sym)
        return "".join(res)

    def get_raw_content(self) -> str:
        return "".join(self.content)

class TuringMachine:
    def __init__(self, name: str, description: str, states: List[str], input_alphabet: List[str],
                 tape_alphabet: List[str], blank: str, start_state: str, accept_states: List[str],
                 reject_states: List[str], transitions: List[Dict[str, Any]]):
        self.name = name
        self.description = description
        self.states = set(states)
        self.input_alphabet = set(input_alphabet)
        self.tape_alphabet = set(tape_alphabet)
        self.blank = blank
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.reject_states = set(reject_states)
        
        self.transitions = {}
        for t in transitions:
            key = (t['state'], str(t['read']))
            self.transitions[key] = (t['next'], str(t['write']), t['move'])

    @classmethod
    def from_yaml(cls, filepath: str) -> "TuringMachine":
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            required_keys = ['name', 'description', 'states', 'input_alphabet', 'tape_alphabet',
                             'blank', 'start_state', 'accept_states', 'reject_states', 'transitions']
            for k in required_keys:
                if k not in data:
                    raise ValueError(f"Geçersiz YAML: Eksik anahtar '{k}'")
                    
            return cls(**data)
        except ValueError as e:
            raise e
        except Exception as e:
            raise ValueError(f"YAML yüklenirken hata oluştu: {str(e)}")

    def run(self, input_string: str, max_steps: int = 1000, verbose: bool = False) -> RunResult:
        tape = Tape(input_string, self.blank)
        current_state = self.start_state
        history = []
        steps = 0
        
        while steps < max_steps:
            config = Configuration(
                state=current_state,
                tape=tape.get_raw_content(),
                head_position=tape.head_position
            )
            history.append(config)

            if current_state in self.accept_states:
                if verbose:
                    print(f"Adım {steps} | Durum: {current_state} | Şerit: {tape} | Kabul edildi.")
                return RunResult(True, "accept", tape.get_raw_content(), steps, history)

            if current_state in self.reject_states:
                if verbose:
                    print(f"Adım {steps} | Durum: {current_state} | Şerit: {tape} | Reddedildi.")
                return RunResult(False, "reject", tape.get_raw_content(), steps, history)

            read_symbol = tape.read()
            transition = self.transitions.get((current_state, read_symbol))

            if not transition:
                if verbose:
                    print(f"Adım {steps} | Durum: {current_state} | Şerit: {tape} | Geçerli geçiş bulunamadı (no_transition).")
                return RunResult(False, "no_transition", tape.get_raw_content(), steps, history)

            next_state, write_symbol, move_dir = transition
            
            if verbose:
                print(f"Adım {steps} | Durum: {current_state} | Şerit: {tape} | Hareket: {move_dir}")

            tape.write(write_symbol)
            tape.move(move_dir)
            current_state = next_state
            steps += 1

        history.append(Configuration(current_state, tape.get_raw_content(), tape.head_position))
        if verbose:
            print(f"Adım {steps} | Durum: {current_state} | Şerit: {tape} | Zaman aşımı (timeout).")
        return RunResult(False, "timeout", tape.get_raw_content(), steps, history)

SingleTapeTM = TuringMachine
