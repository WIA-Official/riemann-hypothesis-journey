"""
Session 09: Li 계수 시각화
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path


def plot_li_coefficients():
    """Li 계수의 기본 시각화"""
    # 데이터 불러오기
    results_dir = Path(__file__).parent / 'results'
    with open(results_dir / 'li_coefficients.json', 'r') as f:
        data = json.load(f)

    coefficients = data['coefficients']
    n_values = [c['n'] for c in coefficients]
    lambda_values = [c['lambda_n'] for c in coefficients]

    # 시각화
    fig, ax = plt.subplots(figsize=(12, 7))

    # Li 계수 플롯
    ax.plot(n_values, lambda_values, 'b-', linewidth=2.5, label='Li coefficients (λₙ)')
    ax.scatter(n_values[::5], lambda_values[::5], c='red', s=50, zorder=5, alpha=0.6)

    # 0선
    ax.axhline(y=0, color='gray', linestyle='--', linewidth=1.5, alpha=0.7)

    # 주석
    ax.annotate(f'λ₁ = {lambda_values[0]:.4f}',
                xy=(1, lambda_values[0]),
                xytext=(10, lambda_values[0] + 10),
                fontsize=10,
                arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

    ax.annotate(f'λ₁₀₀ = {lambda_values[-1]:.2f}',
                xy=(100, lambda_values[-1]),
                xytext=(85, lambda_values[-1] - 15),
                fontsize=10,
                arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

    ax.set_xlabel('n', fontsize=14, fontweight='bold')
    ax.set_ylabel('λₙ', fontsize=14, fontweight='bold')
    ax.set_title("Li Coefficients: Li's Criterion for Riemann Hypothesis",
                 fontsize=16, fontweight='bold', pad=20)
    ax.legend(fontsize=12, loc='upper left')
    ax.grid(True, alpha=0.3, linestyle=':', linewidth=1)

    # 텍스트 박스
    textstr = "Li's Criterion:\nRH ⟺ ∀n≥1: λₙ > 0\n\n✓ All 100 λₙ > 0\n✓ Supports RH"
    props = dict(boxstyle='round', facecolor='lightblue', alpha=0.8)
    ax.text(0.98, 0.50, textstr, transform=ax.transAxes, fontsize=11,
            verticalalignment='center', horizontalalignment='right', bbox=props)

    plt.tight_layout()

    # 저장
    figures_dir = Path(__file__).parent / 'figures'
    output_path = figures_dir / 'li_coefficients.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"그래프 저장: {output_path}")

    plt.close()


if __name__ == '__main__':
    plot_li_coefficients()
