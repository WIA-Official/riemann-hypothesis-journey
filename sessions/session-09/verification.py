"""
Session 09: Li's Criterion - RH 연결 및 검증

Li's Criterion과 Riemann Hypothesis의 동치성을 검증하고 문서화합니다.
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path


def load_results(results_dir):
    """저장된 결과를 불러옵니다."""
    li_path = Path(results_dir) / 'li_coefficients.json'
    asymp_path = Path(results_dir) / 'asymptotic_fit.json'

    with open(li_path, 'r', encoding='utf-8') as f:
        li_data = json.load(f)

    with open(asymp_path, 'r', encoding='utf-8') as f:
        asymp_data = json.load(f)

    return li_data, asymp_data


def li_rh_equivalence_analysis(li_data, asymp_data):
    """
    Li's Criterion ⟺ RH 동치성 분석

    Li's Criterion (1997, Xian-Jin Li):
        RH는 다음과 동치이다:
        ∀n ≥ 1: λₙ > 0

    여기서 λₙ = Σ_ρ [1 - (1 - 1/ρ)ⁿ]
    (합은 모든 비자명 영점 ρ에 대해)
    """
    print("=" * 70)
    print("Li's Criterion ⟺ Riemann Hypothesis")
    print("=" * 70)
    print()

    print("【정리】Li's Criterion (Xian-Jin Li, 1997)")
    print("-" * 70)
    print("Riemann Hypothesis는 다음과 동치이다:")
    print()
    print("  RH ⟺ ∀n ≥ 1: λₙ > 0")
    print()
    print("여기서 Li 계수 λₙ은 다음과 같이 정의된다:")
    print()
    print("  λₙ = Σ_ρ [1 - (1 - 1/ρ)ⁿ]")
    print("  (합은 ζ(s)의 모든 비자명 영점 ρ에 대해)")
    print()
    print("또는 동등하게:")
    print()
    print("  λₙ = (1/(n-1)!) [dⁿ/dsⁿ (sⁿ⁻¹ log ξ(s))]_{s=1}")
    print("  (여기서 ξ(s) = ½s(s-1)π^(-s/2)Γ(s/2)ζ(s))")
    print()

    # 검증 결과
    verification = li_data['verification']
    coefficients = li_data['coefficients']

    print("=" * 70)
    print("수치 검증 결과")
    print("=" * 70)
    print()

    print(f"✓ 계산된 Li 계수 개수: {verification['total_computed']}")
    print(f"✓ 사용된 영점 개수: {li_data['metadata']['num_zeros_used']}")
    print(f"✓ 계산 정밀도: {li_data['metadata']['precision']} decimal places")
    print()

    # 양수 조건 확인
    all_positive = verification['all_positive']
    print(f"{'✓' if all_positive else '✗'} 모든 λₙ > 0: {all_positive}")

    if all_positive:
        print()
        print("  → Li's Criterion 만족!")
        print("  → 첫 100개 항에 대해 RH와 일치하는 수치적 증거")
    else:
        print()
        print(f"  → 음수 인덱스: {verification['negative_indices']}")
        print("  → Li's Criterion 위배 → RH에 대한 반증!")

    print()
    print(f"✓ 최솟값: λ_{verification['min_at_n']} = {verification['min_lambda']:.10f}")
    print(f"✓ 최댓값: λ_{verification['max_at_n']} = {verification['max_lambda']:.10f}")

    # 점근 행동
    print()
    print("=" * 70)
    print("점근 행동")
    print("=" * 70)
    print()

    print("RH 하에서 Li 계수는 다음의 점근 행동을 따른다:")
    print()
    print("  λₙ ~ ½ n log n  (n → ∞)")
    print()

    stats = asymp_data['statistics']
    print(f"평균 비율 λₙ / (½ n log n): {stats['mean_ratio']:.6f}")
    print(f"표준편차: {stats['std_ratio']:.6f}")
    print()

    if stats['mean_ratio'] < 0.5:
        print("⚠ 주의: 비율이 예상보다 낮습니다.")
        print("  → 영점 개수가 충분하지 않을 수 있습니다.")
        print("  → 또는 n 범위가 작아 점근 행동이 아직 나타나지 않았습니다.")
    elif 0.9 <= stats['mean_ratio'] <= 1.1:
        print("✓ 비율이 1에 가깝습니다!")
        print("  → 점근 공식과 잘 일치합니다.")

    # 패턴 분석
    print()
    print("=" * 70)
    print("패턴 분석")
    print("=" * 70)
    print()

    # 증가 패턴 확인
    lambda_values = [c['lambda_n'] for c in coefficients]
    is_increasing = all(lambda_values[i] < lambda_values[i+1]
                        for i in range(len(lambda_values)-1))

    print(f"✓ 단조증가: {is_increasing}")

    if is_increasing:
        print("  → λₙ은 n에 대해 단조증가합니다.")
    else:
        print("  → 일부 구간에서 감소가 발생합니다.")

    # 증가율 분석
    growth_rates = []
    for i in range(1, len(lambda_values)):
        if lambda_values[i-1] != 0:
            rate = (lambda_values[i] - lambda_values[i-1]) / lambda_values[i-1]
            growth_rates.append(rate)

    avg_growth = np.mean(growth_rates)
    print(f"\n평균 증가율: {avg_growth:.6f}")

    # 결과 요약
    result = {
        'li_criterion_satisfied': all_positive,
        'supports_rh': all_positive,
        'num_coefficients_checked': verification['total_computed'],
        'all_positive': all_positive,
        'monotone_increasing': is_increasing,
        'average_growth_rate': avg_growth,
        'asymptotic_ratio_mean': stats['mean_ratio'],
        'min_lambda': verification['min_lambda'],
        'max_lambda': verification['max_lambda']
    }

    return result


def plot_positivity_check(li_data, output_dir):
    """양수 조건 확인 시각화"""
    coefficients = li_data['coefficients']
    n_values = [c['n'] for c in coefficients]
    lambda_values = [c['lambda_n'] for c in coefficients]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # (1) Li coefficients plot
    ax1 = axes[0, 0]
    colors = ['green' if c['positive'] else 'red' for c in coefficients]
    ax1.scatter(n_values, lambda_values, c=colors, s=30, alpha=0.7)
    ax1.plot(n_values, lambda_values, 'b-', alpha=0.3, linewidth=1)
    ax1.axhline(y=0, color='red', linestyle='--', linewidth=2, label='y=0 (critical)')
    ax1.set_xlabel('n', fontsize=12)
    ax1.set_ylabel('Lambda_n', fontsize=12)
    ax1.set_title('Li Coefficients: Positivity Check', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)

    # (2) First 20 coefficients (zoomed)
    ax2 = axes[0, 1]
    n_zoom = n_values[:20]
    lambda_zoom = lambda_values[:20]
    ax2.bar(n_zoom, lambda_zoom, color='steelblue', alpha=0.7)
    ax2.axhline(y=0, color='red', linestyle='--', linewidth=2)
    ax2.set_xlabel('n', fontsize=12)
    ax2.set_ylabel('Lambda_n', fontsize=12)
    ax2.set_title('First 20 Li Coefficients', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')

    # (3) Growth rate
    ax3 = axes[1, 0]
    growth = [lambda_values[i] - lambda_values[i-1] for i in range(1, len(lambda_values))]
    ax3.plot(n_values[1:], growth, 'purple', linewidth=2)
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax3.set_xlabel('n', fontsize=12)
    ax3.set_ylabel('Delta Lambda_n = Lambda_n - Lambda_{n-1}', fontsize=12)
    ax3.set_title('Growth Rate', fontsize=14, fontweight='bold')
    ax3.grid(True, alpha=0.3)

    # (4) Log scale
    ax4 = axes[1, 1]
    ax4.semilogy(n_values, lambda_values, 'b-', linewidth=2)
    ax4.set_xlabel('n', fontsize=12)
    ax4.set_ylabel('Lambda_n (log scale)', fontsize=12)
    ax4.set_title('Li Coefficients (Log Scale)', fontsize=14, fontweight='bold')
    ax4.grid(True, alpha=0.3, which='both')

    plt.tight_layout()

    output_path = Path(output_dir) / 'positivity_check.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"그래프 저장: {output_path}")

    plt.close()


def save_verification_result(result, output_dir):
    """검증 결과를 저장합니다."""
    output_path = Path(output_dir) / 'verification_result.json'

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"검증 결과 저장: {output_path}")
    return output_path


def main():
    """메인 실행 함수"""
    print("=" * 70)
    print("Session 09: Phase 3 - Li-RH 동치성 검증")
    print("=" * 70)
    print()

    # 결과 불러오기
    results_dir = Path(__file__).parent / 'results'
    li_data, asymp_data = load_results(results_dir)

    # Li-RH 동치성 분석
    result = li_rh_equivalence_analysis(li_data, asymp_data)

    # 시각화
    print()
    print("=" * 70)
    print("시각화 생성 중...")
    print("=" * 70)

    figures_dir = Path(__file__).parent / 'figures'
    plot_positivity_check(li_data, figures_dir)

    # 검증 결과 저장
    print()
    save_verification_result(result, results_dir)

    # 최종 결론
    print()
    print("=" * 70)
    print("최종 결론")
    print("=" * 70)
    print()

    if result['supports_rh']:
        print("✓ Li's Criterion 만족: 모든 λₙ > 0")
        print(f"✓ 첫 {result['num_coefficients_checked']}개 Li 계수가 양수")
        print("✓ 이는 Riemann Hypothesis를 지지하는 강력한 수치적 증거입니다.")
        print()
        print("【의의】")
        print("  • Li's Criterion은 RH와 완전히 동치입니다.")
        print("  • 무한히 많은 영점의 위치 문제를 무한 수열의 양수성 문제로 변환")
        print("  • 새로운 접근 방향과 통찰 제공")
    else:
        print("✗ Li's Criterion 위배: 일부 λₙ ≤ 0")
        print("✗ 이는 Riemann Hypothesis에 대한 반증입니다!")

    print()
    print("=" * 70)
    print("Phase 3 완료!")
    print("=" * 70)
    print()


if __name__ == '__main__':
    main()
