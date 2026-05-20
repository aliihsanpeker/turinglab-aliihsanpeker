import yaml
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from turinglab.tm_engine import Tape

@dataclass
class MultiTapeConfiguration:
    state: str
    tapes: List[str]
    head_positions: List[int]

@dataclass
class MultiTapeRunResult:
    accepted: bool
    reason: str
    final_tapes: List[str]
    steps: int
    history: List[MultiTapeConfiguration]

class MultiTapeTuringMachine:
    def __init__(self, name: str, description: str, states: List[str], input_alphabet: List[str],
                 tape_alphabet: List[str], blank: str, start_state: str, accept_states: List[str],
                 reject_states: List[str], transitions: List[Dict[str, Any]], num_tapes: int):
        self.name = name
        self.description = description
        self.states = set(states)
        self.input_alphabet = set(input_alphabet)
        self.tape_alphabet = set(tape_alphabet)
        self.blank = blank
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.reject_states = set(reject_states)
        self.num_tapes = num_tapes
        
        self.transitions = {}
        for t in transitions:
            read_symbols = self._normalize_list_or_str(t['read'])
            write_symbols = self._normalize_list_or_str(t['write'])
            move_dirs = self._normalize_list_or_str(t['move'])
            
            if len(read_symbols) != self.num_tapes:
                raise ValueError(f"Transition 'read' length {len(read_symbols)} does not match num_tapes {self.num_tapes}")
            if len(write_symbols) != self.num_tapes:
                raise ValueError(f"Transition 'write' length {len(write_symbols)} does not match num_tapes {self.num_tapes}")
            if len(move_dirs) != self.num_tapes:
                raise ValueError(f"Transition 'move' length {len(move_dirs)} does not match num_tapes {self.num_tapes}")

            key = (t['state'], tuple(read_symbols))
            self.transitions[key] = (t['next'], tuple(write_symbols), tuple(move_dirs))

    def _normalize_list_or_str(self, val: Any) -> List[str]:
        if isinstance(val, list):
            return [str(x) for x in val]
        elif isinstance(val, str):
            return list(val)
        else:
            return [str(val)]

    @classmethod
    def from_yaml(cls, filepath: str) -> "MultiTapeTuringMachine":
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            required_keys = ['name', 'description', 'states', 'input_alphabet', 'tape_alphabet',
                             'blank', 'start_state', 'accept_states', 'reject_states', 'transitions', 'num_tapes']
            for k in required_keys:
                if k not in data:
                    raise ValueError(f"Geçersiz YAML: Eksik anahtar '{k}'")
                    
            return cls(**data)
        except ValueError as e:
            raise e
        except Exception as e:
            raise ValueError(f"YAML yüklenirken hata oluştu: {str(e)}")

    def run(self, input_string: str, max_steps: int = 1000, verbose: bool = False) -> MultiTapeRunResult:
        tapes = []
        tapes.append(Tape(input_string, self.blank))
        for _ in range(self.num_tapes - 1):
            tapes.append(Tape("", self.blank))
            
        current_state = self.start_state
        history = []
        steps = 0
        
        while steps < max_steps:
            config = MultiTapeConfiguration(
                state=current_state,
                tapes=[t.get_raw_content() for t in tapes],
                head_positions=[t.head_position for t in tapes]
            )
            history.append(config)

            if current_state in self.accept_states:
                if verbose:
                    tape_strs = " | ".join(f"Şerit {i+1}: {tapes[i]}" for i in range(self.num_tapes))
                    print(f"Adım {steps} | Durum: {current_state} | {tape_strs} | Kabul edildi.")
                return MultiTapeRunResult(True, "accept", [t.get_raw_content() for t in tapes], steps, history)

            if current_state in self.reject_states:
                if verbose:
                    tape_strs = " | ".join(f"Şerit {i+1}: {tapes[i]}" for i in range(self.num_tapes))
                    print(f"Adım {steps} | Durum: {current_state} | {tape_strs} | Reddedildi.")
                return MultiTapeRunResult(False, "reject", [t.get_raw_content() for t in tapes], steps, history)

            read_symbols = tuple(t.read() for t in tapes)
            transition = self.transitions.get((current_state, read_symbols))

            if not transition:
                if verbose:
                    tape_strs = " | ".join(f"Şerit {i+1}: {tapes[i]}" for i in range(self.num_tapes))
                    print(f"Adım {steps} | Durum: {current_state} | {tape_strs} | Geçerli geçiş bulunamadı (no_transition).")
                return MultiTapeRunResult(False, "no_transition", [t.get_raw_content() for t in tapes], steps, history)

            next_state, write_symbols, move_dirs = transition
            
            if verbose:
                tape_strs = " | ".join(f"Şerit {i+1}: {tapes[i]}" for i in range(self.num_tapes))
                moves_str = ",".join(move_dirs)
                print(f"Adım {steps} | Durum: {current_state} | {tape_strs} | Hareket: {moves_str}")

            for i in range(self.num_tapes):
                tapes[i].write(write_symbols[i])
                tapes[i].move(move_dirs[i])
                
            current_state = next_state
            steps += 1

        final_config = MultiTapeConfiguration(
            state=current_state,
            tapes=[t.get_raw_content() for t in tapes],
            head_positions=[t.head_position for t in tapes]
        )
        history.append(final_config)
        if verbose:
            tape_strs = " | ".join(f"Şerit {i+1}: {tapes[i]}" for i in range(self.num_tapes))
            print(f"Adım {steps} | Durum: {current_state} | {tape_strs} | Zaman aşımı (timeout).")
        return MultiTapeRunResult(False, "timeout", [t.get_raw_content() for t in tapes], steps, history)
