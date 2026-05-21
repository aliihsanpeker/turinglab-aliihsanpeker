import yaml
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from collections import deque
import copy
from turinglab.tm_engine import Tape, Configuration

@dataclass
class NTMRunResult:
    accepted: bool
    reason: str
    final_tape: str
    steps: int
    history: List[Configuration]
    accepting_paths: List[List[Configuration]]

class NondeterministicTM:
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
            if key not in self.transitions:
                self.transitions[key] = []
            self.transitions[key].append((t['next'], str(t['write']), t['move']))

    @classmethod
    def from_yaml(cls, filepath: str) -> "NondeterministicTM":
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

    def run(self, input_string: str, max_depth: int = 100, max_branches: int = 10, verbose: bool = False) -> NTMRunResult:
        """
        Runs the NTM using Breadth-First Search (BFS) to explore the computation tree.
        """
        initial_tape = Tape(input_string, self.blank)
        initial_config = Configuration(
            state=self.start_state,
            tape=initial_tape.get_raw_content(),
            head_position=initial_tape.head_position
        )
        
        # Queue elements format: (current_state, Tape, PathHistory, current_depth)
        queue = deque([(self.start_state, initial_tape, [initial_config], 0)])
        steps = 0
        
        while queue:
            state, tape, history, depth = queue.popleft()
            steps += 1
            
            if verbose:
                print(f"Adım {steps} (Derinlik {depth}) | Durum: {state} | Şerit: {tape}")
                
            if state in self.accept_states:
                if verbose:
                    print(f"KABUL EDİLDİ: {state} derinliğinde kabul durumuna ulaşıldı.")
                return NTMRunResult(
                    accepted=True,
                    reason="accept",
                    final_tape=tape.get_raw_content(),
                    steps=steps,
                    history=history,
                    accepting_paths=[history]
                )
                
            if state in self.reject_states:
                continue
                
            if depth >= max_depth:
                continue
                
            read_symbol = tape.read()
            choices = self.transitions.get((state, read_symbol), [])
            choices = choices[:max_branches]
            
            for next_state, write_symbol, move_dir in choices:
                next_tape = copy.deepcopy(tape)
                next_tape.write(write_symbol)
                next_tape.move(move_dir)
                
                next_config = Configuration(
                    state=next_state,
                    tape=next_tape.get_raw_content(),
                    head_position=next_tape.head_position
                )
                
                queue.append((next_state, next_tape, history + [next_config], depth + 1))
                
        return NTMRunResult(
            accepted=False,
            reason="reject",
            final_tape=input_string,
            steps=steps,
            history=[],
            accepting_paths=[]
        )
