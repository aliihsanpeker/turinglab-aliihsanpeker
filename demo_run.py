import sys
import os


sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from turinglab import SingleTapeTM

def run_demo():
    print("=" * 70)
    print("  DEMO 1: Unary to Binary Turing Machine (machines/unary_to_binary.yaml)")
    print("=" * 70)
    input_str = "111"
    print(f"Girdi: '{input_str}' (Unary 3)")
    print("Makine çalıştırılıyor...\n")
    
    tm = SingleTapeTM.from_yaml("machines/unary_to_binary.yaml")
    result = tm.run(input_str, verbose=True)
    
    print("\n" + "=" * 70)
    print("  DEMO 2: Student Choice - Parenthesis Checker (machines/student_choice.yaml)")
    print("=" * 70)
    
    tm_par = SingleTapeTM.from_yaml("machines/student_choice.yaml")
    
    # Geçerli parantez testi
    input_valid = "(())"
    print(f"\n[Test 1] Dengeli Parantez Girdisi: '{input_valid}'")
    print("Makine çalıştırılıyor...\n")
    tm_par.run(input_valid, verbose=True)
    
    # Geçersiz parantez testi
    input_invalid = "(()"
    print(f"\n[Test 2] Dengesiz Parantez Girdisi: '{input_invalid}'")
    print("Makine çalıştırılıyor...\n")
    tm_par.run(input_invalid, verbose=True)
    
    print("\n" + "=" * 70)
    print("  DEMO SUNUMU BAŞARIYLA TAMAMLANDI!")
    print("=" * 70)

if __name__ == "__main__":
    run_demo()
