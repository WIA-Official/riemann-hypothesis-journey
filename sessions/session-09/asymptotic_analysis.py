"""
Session 09: Li's Criterion - 점근 분석

Li 계수의 점근 행동을 분석합니다:
λₙ ~ ½ n log n (RH 가정 하에)
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

def load_li_coefficients(results_dir):
    """저장된 Li 계수를 불러옵니다."""
    file_path = Path(results_dir) / 'li_coefficients.json'

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data


def asymptotic_analysis(coefficients, verbose=True):
    """
    λₙ의 점근 행동:
    λₙ ~ ½ n log n  (RH 가정 하에)

    이 관계 검증
    """
    n_values = [c['n'] for c in coefficients]
    lambda_values = [c['lambda_n'] for c in coefficients]

    # 이론적 예측: ½ n log n
    theoretical = [0.5 * n * np.log(n) if n > 1 else 0 for n in n_values]

    # n=1일 때 특별 처리
    theoretical[0] = lambda_values[0]  # n=1은 비교에서 제외

    # 비율 분석: λₙ / (½ n log n)
    ratios = []
    for i, (lam, theo) in enumerate(zip(lambda_values, theoretical)):
        if n_values[i] > 1 and theo != 0:
            ratios.append(lam / theo)
        else:
            ratios.append(None)

    # None 제외한 유효한 비율
    valid_ratios = [r for r in ratios if r is not None]
    valid_n = [n_values[i] for i, r in enumerate(ratios) if r is not None]

    # 차이 분석: λₙ - ½ n log n
    differences = []
    for i, (lam, theo) in enumerate(zip(lambda_values, theoretical)):
        if n_values[i] > 1:
            differences.append(lam - theo)
        else:
            differences.append(None)

    valid_diffs = [d for d in differences if d is not None]

    if verbose:
        print("=" * 70)
        print("점근 분석: λₙ ~ ½ n log n")
        print("=" * 70)
        print()
        print("샘플 비교:")
        print(f"{'n':>5} {'λₙ':>15} {'½ n log n':>15} {'비율':>10} {'차이':>12}")
        print("-" * 70)

        sample_indices = [1, 2, 5, 10, 20, 30, 50, 75, 99]
        for i in sample_indices:
            if i < len(n_values):
                n = n_values[i]
                lam = lambda_values[i]
                theo = theoretical[i]
                if n > 1:
                    ratio = ratios[i]
                    diff = differences[i]
                    print(f"{n:5d} {lam:15.8f} {theo:15.8f} {ratio:10.6f} {diff:12.6f}")

    # 통계
    mean_ratio = np.mean(valid_ratios[5:])  # 처음 몇 개 제외
    std_ratio = np.std(valid_ratios[5:])
    min_ratio = np.min(valid_ratios)
    max_ratio = np.max(valid_ratios)

    mean_diff = np.mean(valid_diffs[5:])
    std_diff = np.std(valid_diffs[5:])

    if verbose:
        print()
        print("=" * 70)
        print("통계 (n > 5)")
        print("=" * 70)
        print(f"평균 비율: {mean_ratio:.6f}")
        print(f"표준편차:   {std_ratio:.6f}")
        print(f"최소 비율: {min_ratio:.6f}")
        print(f"최대 비율: {max_ratio:.6f}")
        print()
        print(f"평균 차이: {mean_diff:.6f}")
        print(f"표준편차:   {std_diff:.6f}")

    results = {
        'n_values': n_values,
        'lambda_values': lambda_values,
        'theoretical': theoretical,
        'ratios': ratios,
        'differences': differences,
        'statistics': {
            'mean_ratio': mean_ratio,
            'std_ratio': std_ratio,
            'min_ratio': min_ratio,
            'max_ratio': max_ratio,
            'mean_difference': mean_diff,
            'std_difference': std_diff
        }
    }

    return results


def save_analysis(analysis, output_dir):
    """점근 분석 결과를 저장합니다."""
    output_path = Path(output_dir) / 'asymptotic_fit.json'

    # JSON 직렬화를 위해 None을 문자열로 변환
    data = {
        'n_values': analysis['n_values'],
        'lambda_values': analysis['lambda_values'],
        'theoretical': analysis['theoretical'],
        'ratios': [r if r is not None else 'null' for r in analysis['ratios']],
        'differences': [d if d is not None else 'null' for d in analysis['differences']],
        'statistics': analysis['statistics']
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n결과 저장: {output_path}")
    return output_path


def plot_asymptotic_comparison(analysis, output_dir):
    """점근 비교 그래프를 생성합니다."""
    n_values = analysis['n_values']
    lambda_values = analysis['lambda_values']
    theoretical = analysis['theoretical']
    ratios = [r for r in analysis['ratios'] if r is not None]
    valid_n = [n_values[i] for i, r in enumerate(analysis['ratios']) if r is not None]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # (1) λₙ vs ½ n log n
    ax1 = axes[0, 0]
    ax1.plot(n_values, lambda_values, 'b-', label='λₙ (실제)', linewidth=2)
    ax1.plot(n_values[1:], theoretical[1:], 'r--', label='½ n log n (이론)', linewidth=2)
    ax1.set_xlabel('n', fontsize=12)
    ax1.set_ylabel('값', fontsize=12)
    ax1.set_title('Li 계수 vs 점근 공식', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)

    # (2) 비율: λₙ / (½ n log n)
    ax2 = axes[0, 1]
    ax2.plot(valid_n, ratios, 'g-', linewidth=2)
    ax2.axhline(y=1, color='r', linestyle='--', linewidth=1.5, label='이상적 비율 (1)')
    mean_ratio = np.mean(ratios[5:])
    ax2.axhline(y=mean_ratio, color='orange', linestyle=':', linewidth=1.5,
                label=f'평균 비율 ({mean_ratio:.4f})')
    ax2.set_xlabel('n', fontsize=12)
    ax2.set_ylabel('λₙ / (½ n log n)', fontsize=12)
    ax2.set_title('점근 비율', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)

    # (3) 차이: λₙ - ½ n log n
    differences = [analysis['differences'][i] for i in range(len(analysis['differences']))
                   if analysis['differences'][i] is not None]
    diff_n = [n_values[i] for i in range(len(analysis['differences']))
              if analysis['differences'][i] is not None]

    ax3 = axes[1, 0]
    ax3.plot(diff_n, differences, 'm-', linewidth=2)
    ax3.axhline(y=0, color='k', linestyle='-', linewidth=1)
    ax3.set_xlabel('n', fontsize=12)
    ax3.set_ylabel('λₙ - ½ n log n', fontsize=12)
    ax3.set_title('점근 차이', fontsize=14, fontweight='bold')
    ax3.grid(True, alpha=0.3)

    # (4) Log-log 플롯
    ax4 = axes[1, 1]
    ax4.loglog(n_values[1:], lambda_values[1:], 'b-', label='λₙ', linewidth=2)
    ax4.loglog(n_values[1:], theoretical[1:], 'r--', label='½ n log n', linewidth=2)
    ax4.set_xlabel('n (log scale)', fontsize=12)
    ax4.set_ylabel('값 (log scale)', fontsize=12)
    ax4.set_title('Log-Log 플롯', fontsize=14, fontweight='bold')
    ax4.legend(fontsize=10)
    ax4.grid(True, alpha=0.3, which='both')

    plt.tight_layout()

    # 저장
    output_path = Path(output_dir) / 'asymptotic_comparison.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"그래프 저장: {output_path}")

    plt.close()


def main():
    """메인 실행 함수"""
    print("=" * 70)
    print("Session 09: Phase 2 - 점근 분석")
    print("=" * 70)
    print()

    # Li 계수 불러오기
    results_dir = Path(__file__).parent / 'results'
    data = load_li_coefficients(results_dir)

    print(f"불러온 Li 계수 개수: {len(data['coefficients'])}")
    print()

    # 점근 분석
    analysis = asymptotic_analysis(data['coefficients'], verbose=True)

    # 결과 저장
    save_analysis(analysis, results_dir)

    # 시각화
    print()
    print("=" * 70)
    print("시각화 생성 중...")
    print("=" * 70)

    figures_dir = Path(__file__).parent / 'figures'
    plot_asymptotic_comparison(analysis, figures_dir)

    # 결론
    print()
    print("=" * 70)
    print("결론")
    print("=" * 70)

    stats = analysis['statistics']
    print(f"✓ λₙ / (½ n log n)의 평균 비율: {stats['mean_ratio']:.6f}")

    if 0.95 <= stats['mean_ratio'] <= 1.05:
        print("✓ 평균 비율이 1에 매우 가깝습니다!")
        print("✓ Li 계수가 점근 공식 λₙ ~ ½ n log n을 잘 따릅니다.")
    else:
        print(f"⚠ 평균 비율이 1에서 다소 벗어납니다.")

    print(f"✓ 표준편차: {stats['std_ratio']:.6f}")
    print()
    print("✓ Phase 2 완료: 점근 행동 검증 완료")
    print()


if __name__ == '__main__':
    main()
