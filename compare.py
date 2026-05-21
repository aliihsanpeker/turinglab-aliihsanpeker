import os
import matplotlib.pyplot as plt
from turinglab.tm_engine import TuringMachine
from turinglab.multi_tape import MultiTapeTuringMachine

def main():
    # Paths
    machines_dir = os.path.join(os.path.dirname(__file__), "machines")
    docs_dir = os.path.join(os.path.dirname(__file__), "docs")
    os.makedirs(docs_dir, exist_ok=True)
    
    single_tape_path = os.path.join(machines_dir, "single_tape_anbncn.yaml")
    three_tape_path = os.path.join(machines_dir, "three_tape_anbncn.yaml")
    
    # Load machines
    single_tm = TuringMachine.from_yaml(single_tape_path)
    three_tm = MultiTapeTuringMachine.from_yaml(three_tape_path)
    
    # Collect data
    n_values = list(range(0, 16))
    input_lengths = [3 * n for n in n_values]
    single_steps = []
    three_steps = []
    
    print("Running Turing Machines and collecting step counts...")
    for n in n_values:
        input_str = "a" * n + "b" * n + "c" * n
        
        # Run single-tape TM
        res_single = single_tm.run(input_str, max_steps=10000)
        if not res_single.accepted and n > 0:
            print(f"Warning: Single tape rejected input for n={n}")
        single_steps.append(res_single.steps)
        
        # Run three-tape TM
        res_three = three_tm.run(input_str, max_steps=10000)
        if not res_three.accepted and n > 0:
            print(f"Warning: Three tape rejected input for n={n}")
        three_steps.append(res_three.steps)
        
        print(f"n = {n:2d} (Len = {3*n:2d}) | Single-Tape: {res_single.steps:4d} steps | Multi-Tape (3): {res_three.steps:4d} steps")

    # Styling the plot to be extremely premium and modern (Dark Mode & Vibrant Colors)
    plt.style.use('dark_background')
    
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    
    # Elegant grid and background colors
    ax.set_facecolor('#1e1e24')
    fig.patch.set_facecolor('#121214')
    
    # Plotting curves with modern vibrant colors and glow effect
    # Single-Tape (O(n^2) - Quadratic)
    line_single, = ax.plot(input_lengths, single_steps, color='#ff2a5f', marker='o', 
                           linewidth=2.5, markersize=6, label='Tek Şeritli TM (Single-Tape) - O(N²)',
                           zorder=3)
    # Multi-Tape (O(n) - Linear)
    line_three, = ax.plot(input_lengths, three_steps, color='#00f0ff', marker='s', 
                          linewidth=2.5, markersize=6, label='Çok Şeritli TM (3-Tape) - O(N)',
                          zorder=3)
    
    # Add subtle shadows/glows under the curves
    ax.fill_between(input_lengths, single_steps, color='#ff2a5f', alpha=0.08)
    ax.fill_between(input_lengths, three_steps, color='#00f0ff', alpha=0.08)

    # Customize axes, labels, and titles
    ax.set_title("Turing Makineleri Adım Sayısı Karşılaştırması\n(aⁿbⁿcⁿ Dili Üzerinde Deneysel Analiz)", 
                 fontsize=16, fontweight='bold', color='#ffffff', pad=20, family='sans-serif')
    ax.set_xlabel("Girdi Uzunluğu (3n)", fontsize=12, color='#cccccc', labelpad=10)
    ax.set_ylabel("Toplam İşlem Adımı (Step Count)", fontsize=12, color='#cccccc', labelpad=10)
    
    # Grid configuration
    ax.grid(True, linestyle='--', color='#2a2b36', alpha=0.6, zorder=0)
    
    # Custom ticks styling
    ax.tick_params(colors='#888888', labelsize=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#2a2b36')
    ax.spines['bottom'].set_color('#2a2b36')
    
    # Add data labels for select points to make the visual readable
    for i, n in enumerate(n_values):
        if n in [1, 5, 10, 15]:
            ax.annotate(f"{single_steps[i]}", (input_lengths[i], single_steps[i]),
                        textcoords="offset points", xytext=(0, 10), ha='center',
                        color='#ff2a5f', fontsize=9, fontweight='bold')
            ax.annotate(f"{three_steps[i]}", (input_lengths[i], three_steps[i]),
                        textcoords="offset points", xytext=(0, -15), ha='center',
                        color='#00f0ff', fontsize=9, fontweight='bold')
            
    # Legend styling
    legend = ax.legend(loc='upper left', frameon=True, facecolor='#1e1e24', edgecolor='#2a2b36', 
                       fontsize=11)
    for text in legend.get_texts():
        text.set_color('#ffffff')
        
    plt.tight_layout()
    
    # Save the output image
    comparison_png_path = os.path.join(docs_dir, "comparison.png")
    plt.savefig(comparison_png_path, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    
    print(f"\nSuccess! Comparison plot successfully generated and saved to: {comparison_png_path}")

if __name__ == "__main__":
    main()
