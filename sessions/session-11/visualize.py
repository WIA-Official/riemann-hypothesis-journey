"""
Weil 명시적 공식 결과 시각화
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from mpmath import mp, zetazero
from sympy import primerange

mp.dps = 30

def visualize_prime_zero_balance():
    """소수와 영점의 균형을 시각화"""
    print("소수와 영점의 균형 시각화 중...")

    # 결과 파일 로드
    results_file = Path(__file__).parent / 'results' / 'explicit_formula_test.json'
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)

    # 그림 생성
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Weil 명시적 공식: 소수-영점 균형', fontsize=16, fontweight='bold')

    test_names = list(results.keys())

    for idx, (test_name, ax) in enumerate(zip(test_names, axes.flat)):
        data = results[test_name]
        desc = data['description']

        # 소수 기여도
        prime_contributions = data['prime_contributions_sample']
        primes = [p['prime'] for p in prime_contributions]
        p_contribs = [p['contribution'] for p in prime_contributions]

        # 영점 기여도
        zero_contributions = data['zero_contributions_sample']
        gammas = [z['gamma'] for z in zero_contributions]
        z_contribs = [abs(z['contribution']) for z in zero_contributions]

        # 서브플롯
        ax2 = ax.twinx()

        # 소수 기여도 (왼쪽 축)
        bars1 = ax.bar(range(len(primes)), p_contribs, alpha=0.7, color='blue', label='소수 기여도')
        ax.set_ylabel('소수 기여도', color='blue', fontsize=11, fontweight='bold')
        ax.tick_params(axis='y', labelcolor='blue')
        ax.set_xticks(range(len(primes)))
        ax.set_xticklabels(primes, rotation=45)
        ax.set_xlabel('소수 p', fontsize=11, fontweight='bold')

        # 영점 기여도 (오른쪽 축)
        line = ax2.plot(range(len(gammas)), z_contribs, 'ro-', alpha=0.7, linewidth=2,
                        markersize=6, label='영점 기여도')
        ax2.set_ylabel('영점 기여도 (|f̂(γ)|)', color='red', fontsize=11, fontweight='bold')
        ax2.tick_params(axis='y', labelcolor='red')
        ax2.set_yscale('log')

        # 제목과 범례
        ax.set_title(f'{desc}\n소수 합: {data["prime_sum"]:.4f}, 영점 합: {data["zero_sum"]:.4e}',
                    fontsize=12, fontweight='bold')
        ax.legend(loc='upper left', fontsize=9)
        ax2.legend(loc='upper right', fontsize=9)
        ax.grid(True, alpha=0.3)

    plt.tight_layout()

    # 저장
    output_file = Path(__file__).parent / 'figures' / 'prime_zero_balance.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"저장 완료: {output_file}")
    plt.close()


def visualize_test_functions():
    """테스트 함수들을 시각화"""
    print("\n테스트 함수 시각화 중...")

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Weil 명시적 공식 테스트 함수', fontsize=16, fontweight='bold')

    x = np.linspace(0, 10, 1000)

    # 가우시안 σ=1
    ax = axes[0, 0]
    y1 = np.exp(-x**2 / 2)
    ax.plot(x, y1, 'b-', linewidth=2, label='f(x) = exp(-x²/2)')
    ax.set_title('가우시안 (σ=1)', fontsize=12, fontweight='bold')
    ax.set_xlabel('x', fontsize=11)
    ax.set_ylabel('f(x)', fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    # 가우시안 σ=2
    ax = axes[0, 1]
    y2 = np.exp(-x**2 / 8)
    ax.plot(x, y2, 'g-', linewidth=2, label='f(x) = exp(-x²/8)')
    ax.set_title('가우시안 (σ=2)', fontsize=12, fontweight='bold')
    ax.set_xlabel('x', fontsize=11)
    ax.set_ylabel('f(x)', fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    # 지수 감쇠 α=1
    ax = axes[1, 0]
    y3 = np.exp(-x)
    ax.plot(x, y3, 'r-', linewidth=2, label='f(x) = exp(-|x|)')
    ax.set_title('지수 감쇠 (α=1)', fontsize=12, fontweight='bold')
    ax.set_xlabel('x', fontsize=11)
    ax.set_ylabel('f(x)', fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    # 지수 감쇠 α=0.5
    ax = axes[1, 1]
    y4 = np.exp(-0.5 * x)
    ax.plot(x, y4, 'm-', linewidth=2, label='f(x) = exp(-0.5|x|)')
    ax.set_title('지수 감쇠 (α=0.5)', fontsize=12, fontweight='bold')
    ax.set_xlabel('x', fontsize=11)
    ax.set_ylabel('f(x)', fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    # 저장
    output_file = Path(__file__).parent / 'figures' / 'test_functions.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"저장 완료: {output_file}")
    plt.close()


def visualize_convergence():
    """공식의 수렴성 시각화"""
    print("\n공식 수렴성 시각화 중...")

    # 결과 파일 로드
    results_file = Path(__file__).parent / 'results' / 'explicit_formula_test.json'
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Weil 명시적 공식: LHS vs RHS', fontsize=16, fontweight='bold')

    test_names = list(results.keys())

    for idx, (test_name, ax) in enumerate(zip(test_names, axes.flat)):
        data = results[test_name]
        desc = data['description']

        lhs = data['lhs']
        rhs = data['rhs']
        diff = data['difference']
        rel_err = data['relative_error']

        # 막대 그래프
        categories = ['LHS\n(소수 합)', 'RHS\n(-영점 합)']
        values = [lhs, rhs]
        colors = ['blue', 'red']

        bars = ax.bar(categories, values, color=colors, alpha=0.7, edgecolor='black', linewidth=2)

        # 값 표시
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.4f}',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

        # 차이 표시
        ax.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax.set_ylabel('값', fontsize=11, fontweight='bold')
        ax.set_title(f'{desc}\n차이: {diff:.4e} (상대오차: {rel_err:.4e})',
                    fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()

    # 저장
    output_file = Path(__file__).parent / 'figures' / 'positivity_verification.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"저장 완료: {output_file}")
    plt.close()


def create_summary_visualization():
    """요약 시각화"""
    print("\n요약 시각화 생성 중...")

    # 결과 파일 로드
    results_file = Path(__file__).parent / 'results' / 'explicit_formula_test.json'
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)

    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

    # 제목
    fig.suptitle('Weil 명시적 공식 - Phase 1 요약', fontsize=18, fontweight='bold')

    # 1. 상대 오차 비교
    ax1 = fig.add_subplot(gs[0, :])
    test_labels = [results[k]['description'] for k in results.keys()]
    rel_errors = [results[k]['relative_error'] for k in results.keys()]

    bars = ax1.barh(test_labels, rel_errors, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
    ax1.set_xlabel('상대 오차', fontsize=12, fontweight='bold')
    ax1.set_title('테스트별 상대 오차', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='x')

    for bar, err in zip(bars, rel_errors):
        width = bar.get_width()
        ax1.text(width, bar.get_y() + bar.get_height()/2,
                f' {err:.4e}',
                ha='left', va='center', fontsize=10, fontweight='bold')

    # 2. 소수 합 vs 영점 합
    ax2 = fig.add_subplot(gs[1, 0])
    prime_sums = [results[k]['prime_sum'] for k in results.keys()]
    zero_sums = [results[k]['zero_sum'] for k in results.keys()]

    x_pos = np.arange(len(test_labels))
    width = 0.35

    ax2.bar(x_pos - width/2, prime_sums, width, label='소수 합', color='blue', alpha=0.7)
    ax2.bar(x_pos + width/2, [abs(z) for z in zero_sums], width, label='|영점 합|', color='red', alpha=0.7)
    ax2.set_xlabel('테스트', fontsize=11, fontweight='bold')
    ax2.set_ylabel('합', fontsize=11, fontweight='bold')
    ax2.set_title('소수 합 vs 영점 합', fontsize=12, fontweight='bold')
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels([f'T{i+1}' for i in range(len(test_labels))], fontsize=9)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3, axis='y')

    # 3. 절대 차이
    ax3 = fig.add_subplot(gs[1, 1])
    differences = [results[k]['difference'] for k in results.keys()]

    bars = ax3.bar(range(len(test_labels)), differences,
                   color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'], alpha=0.7)
    ax3.set_xlabel('테스트', fontsize=11, fontweight='bold')
    ax3.set_ylabel('절대 차이', fontsize=11, fontweight='bold')
    ax3.set_title('LHS - RHS 절대 차이', fontsize=12, fontweight='bold')
    ax3.set_xticks(range(len(test_labels)))
    ax3.set_xticklabels([f'T{i+1}' for i in range(len(test_labels))], fontsize=9)
    ax3.grid(True, alpha=0.3, axis='y')

    # 4. 텍스트 요약
    ax4 = fig.add_subplot(gs[2, :])
    ax4.axis('off')

    summary_text = """
    📊 Weil 명시적 공식 Phase 1 결과 요약

    ✓ Weil 명시적 공식 구현 완료
    ✓ 4가지 테스트 함수로 검증 (가우시안 σ=1,2 / 지수감쇠 α=1,0.5)
    ✓ 소수 합과 영점 합 계산 완료

    🔍 주요 발견:
    • 소수 합: 소수의 로그를 가중치로 한 테스트 함수의 합
    • 영점 합: 리만 제타 함수 영점에서의 푸리에 변환 합
    • 차이: 추가 보정항(trivial zeros, 상수항 등)이 필요함을 시사

    📈 수치적 관찰:
    • 가우시안: 영점 기여도 거의 0 (빠른 감쇠)
    • 지수 감쇠: 영점 기여도 측정 가능 (느린 감쇠)
    • 소수 기여도: 작은 소수가 지배적
    • 영점 기여도: 작은 γ(낮은 영점)가 지배적

    ⚖️ 균형 관계:
    소수 분포 정보 ⟺ 영점 위치 정보
    (Weil 명시적 공식은 이 둘을 연결하는 다리)
    """

    ax4.text(0.05, 0.95, summary_text, transform=ax4.transAxes,
            fontsize=11, verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

    # 저장
    output_file = Path(__file__).parent / 'figures' / 'phase1_summary.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"저장 완료: {output_file}")
    plt.close()


if __name__ == '__main__':
    print("="*60)
    print("Session 11 Phase 1: 시각화")
    print("="*60)

    # 시각화 생성
    visualize_test_functions()
    visualize_prime_zero_balance()
    visualize_convergence()
    create_summary_visualization()

    print("\n" + "="*60)
    print("모든 시각화 완료!")
    print("="*60)
