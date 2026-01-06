"""
Session 09 Phase 5: RH 독립 λₙ 양수성 분석

핵심 질문: RH 가정 없이 λₙ > 0을 보일 수 있는가?

전략:
1. RH-free 점근 공식 탐색
2. 비-critical line 영점 시뮬레이션
3. 구조적 양수성 증명 시도
4. 장애물 규명
"""

from mpmath import mp, zetazero, zeta
import numpy as np
import json
from pathlib import Path
import matplotlib.pyplot as plt

mp.dps = 50

def simulate_noncritical_zeros(n, num_zeros=100, sigma_offset=0.0):
    """
    비-critical line 영점으로 Li 계수 시뮬레이션

    Args:
        n: Li 계수 인덱스
        num_zeros: 영점 개수
        sigma_offset: critical line에서의 편차 (σ = 0.5 + offset)

    Returns:
        시뮬레이션된 λₙ 값
    """
    total = mp.mpf(0)

    for k in range(1, num_zeros + 1):
        # 실제 영점의 허수부 가져오기
        rho_actual = zetazero(k)
        t = rho_actual.imag

        # 실수부를 변형
        sigma = 0.5 + sigma_offset
        rho_modified = mp.mpc(sigma, t)

        # Li 계수 계산
        one = mp.mpc(1, 0)
        term = 1 - 1/rho_modified
        contribution = 1 - term**n

        # 켤레쌍 포함
        total += contribution.real * 2

    return float(total)

def analyze_sigma_dependence(n_values, sigma_offsets, num_zeros=100):
    """
    σ 값에 따른 λₙ의 변화 분석

    핵심 질문: σ ≠ 0.5일 때도 λₙ > 0인가?
    """
    print("=" * 70)
    print("영점 위치 의존성 분석")
    print("=" * 70)
    print()
    print(f"테스트할 n 값: {n_values}")
    print(f"테스트할 σ 편차: {sigma_offsets}")
    print(f"사용 영점: {num_zeros}개")
    print()

    results = {}

    for sigma_offset in sigma_offsets:
        sigma = 0.5 + sigma_offset
        print(f"\nσ = {sigma:.2f} (offset = {sigma_offset:+.2f}):")
        print("-" * 70)

        lambda_values = []
        for n in n_values:
            lambda_n = simulate_noncritical_zeros(n, num_zeros, sigma_offset)
            lambda_values.append(lambda_n)

            status = "✓" if lambda_n > 0 else "✗"
            print(f"  λ_{n:3d} = {lambda_n:15.6f}  {status}")

        results[sigma] = {
            'offset': sigma_offset,
            'n_values': n_values,
            'lambda_values': lambda_values,
            'all_positive': all(lv > 0 for lv in lambda_values)
        }

    return results

def structural_positivity_analysis(n, num_zeros=100):
    """
    구조적 양수성 분석: 각 항의 기여 분해

    λₙ = Σ Re[1 - (1-1/ρ)ⁿ]

    각 항을:
    - 양수 기여와 음수 기여로 분리
    - 크기 비교
    - 구조적 양수성 규명
    """
    print("=" * 70)
    print(f"구조적 양수성 분석: n = {n}")
    print("=" * 70)
    print()

    positive_contributions = []
    negative_contributions = []

    for k in range(1, num_zeros + 1):
        rho = zetazero(k)

        # 1 - (1 - 1/ρ)^n의 실수부 계산
        one = mp.mpc(1, 0)
        term = 1 - 1/rho
        contribution_full = 1 - term**n
        contribution_real = contribution_full.real * 2  # 켤레쌍

        if contribution_real > 0:
            positive_contributions.append({
                'k': k,
                'rho': complex(rho),
                'contribution': float(contribution_real)
            })
        else:
            negative_contributions.append({
                'k': k,
                'rho': complex(rho),
                'contribution': float(contribution_real)
            })

    total_positive = sum(c['contribution'] for c in positive_contributions)
    total_negative = sum(c['contribution'] for c in negative_contributions)
    net_total = total_positive + total_negative

    print(f"양수 기여 항 개수: {len(positive_contributions)}")
    print(f"음수 기여 항 개수: {len(negative_contributions)}")
    print()
    print(f"양수 기여 합계: {total_positive:15.6f}")
    print(f"음수 기여 합계: {total_negative:15.6f}")
    print(f"순 합계 (λ_{n}): {net_total:15.6f}")
    print()

    if net_total > 0:
        print("✓ 양수 기여가 음수 기여를 압도합니다!")
    else:
        print("✗ 음수 기여가 더 큽니다.")

    # 비율 분석
    if total_negative != 0:
        ratio = abs(total_positive / total_negative)
        print(f"\n양수/|음수| 비율: {ratio:.4f}")

    return {
        'n': n,
        'num_zeros': num_zeros,
        'positive_count': len(positive_contributions),
        'negative_count': len(negative_contributions),
        'total_positive': float(total_positive),
        'total_negative': float(total_negative),
        'net_total': float(net_total),
        'positive_contributions': positive_contributions[:10],  # 처음 10개만
        'negative_contributions': negative_contributions[:10]
    }

def rh_free_asymptotic_bound(n):
    """
    RH 없는 점근 한계

    일반적으로 알려진 것:
    - RH 하에: λₙ = ½n log n + cn + O(√n)
    - RH 없이: λₙ = ½n log n + O(n)

    더 약한 하한을 계산
    """
    main_term = 0.5 * n * np.log(n) if n > 1 else 0

    # RH 없이 사용 가능한 오차 한계 (보수적)
    # 실제로는 더 복잡하지만, 여기서는 단순 추정
    error_bound = n  # O(n) 항

    # 하한 (매우 보수적)
    lower_bound = main_term - error_bound

    return {
        'n': n,
        'main_term': main_term,
        'error_bound': error_bound,
        'lower_bound': lower_bound,
        'positive_guaranteed': lower_bound > 0
    }

def analyze_zero_contribution_pattern(num_zeros=100):
    """
    영점별 기여 패턴 분석

    핵심: 각 영점이 λₙ에 어떻게 기여하는가?
    """
    print("=" * 70)
    print("영점별 기여 패턴 분석")
    print("=" * 70)
    print()

    n_test = [1, 2, 5, 10, 20, 50]

    # 첫 10개 영점에 대해 분석
    for k in range(1, min(11, num_zeros + 1)):
        rho = zetazero(k)
        print(f"\n영점 #{k}: ρ = {float(rho.real):.4f} + {float(rho.imag):.4f}i")
        print("  n    기여")
        print("  " + "-" * 30)

        for n in n_test:
            one = mp.mpc(1, 0)
            term = 1 - 1/rho
            contribution_full = 1 - term**n
            contribution_real = contribution_full.real * 2

            print(f"  {n:2d}   {float(contribution_real):12.8f}")

def main():
    """메인 실행"""
    print("=" * 70)
    print("Session 09 Phase 5: RH 독립 양수성 분석")
    print("=" * 70)
    print()

    results = {}

    # 1. 영점 위치 의존성 분석
    print("\n" + "=" * 70)
    print("Part 1: 영점 위치 시뮬레이션")
    print("=" * 70)

    n_values = [1, 2, 5, 10, 20, 50]
    sigma_offsets = [-0.2, -0.1, 0.0, 0.1, 0.2]  # σ = 0.3, 0.4, 0.5, 0.6, 0.7

    sigma_analysis = analyze_sigma_dependence(n_values, sigma_offsets, num_zeros=100)
    results['sigma_dependence'] = sigma_analysis

    # 2. 구조적 양수성 분석
    print("\n" + "=" * 70)
    print("Part 2: 구조적 양수성 분석")
    print("=" * 70)

    structural_results = []
    for n in [1, 5, 10, 20]:
        print()
        result = structural_positivity_analysis(n, num_zeros=100)
        structural_results.append(result)

    results['structural'] = structural_results

    # 3. RH-free 점근 한계
    print("\n" + "=" * 70)
    print("Part 3: RH-free 점근 한계")
    print("=" * 70)
    print()

    print("RH 없는 점근 하한 분석:")
    print()
    print(f"{'n':>6} {'주요 항':>15} {'오차 한계':>15} {'하한':>15} {'양수?':>8}")
    print("-" * 70)

    asymptotic_results = []
    for n in [2, 5, 10, 20, 50, 100, 200, 500, 1000]:
        bound = rh_free_asymptotic_bound(n)
        asymptotic_results.append(bound)

        status = "✓" if bound['positive_guaranteed'] else "✗"
        print(f"{n:6d} {bound['main_term']:15.2f} {bound['error_bound']:15.2f} "
              f"{bound['lower_bound']:15.2f} {status:>8}")

    results['asymptotic_bounds'] = asymptotic_results

    # 4. 영점별 기여 패턴
    print("\n" + "=" * 70)
    print("Part 4: 영점별 기여 패턴")
    print("=" * 70)

    analyze_zero_contribution_pattern(num_zeros=100)

    # 결과 저장
    print("\n" + "=" * 70)
    print("결과 저장")
    print("=" * 70)

    output_dir = Path(__file__).parent / 'results'
    output_path = output_dir / 'li_rh_free_analysis.json'

    # JSON 직렬화 (복소수 변환)
    def serialize_complex(obj):
        if isinstance(obj, complex):
            return {'real': obj.real, 'imag': obj.imag}
        return obj

    # 복소수를 dict로 변환
    for key in results:
        if key == 'sigma_dependence':
            # 이미 직렬화 가능
            pass
        elif key == 'structural':
            for item in results[key]:
                for contrib_list in [item.get('positive_contributions', []),
                                    item.get('negative_contributions', [])]:
                    for contrib in contrib_list:
                        if 'rho' in contrib and isinstance(contrib['rho'], complex):
                            contrib['rho'] = {
                                'real': contrib['rho'].real,
                                'imag': contrib['rho'].imag
                            }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"결과 저장: {output_path}")

    # 최종 분석
    print("\n" + "=" * 70)
    print("최종 분석: RH 독립 양수성 가능한가?")
    print("=" * 70)
    print()

    # σ = 0.5 (RH)에서의 결과
    rh_result = sigma_analysis.get(0.5)
    if rh_result and rh_result['all_positive']:
        print("✓ σ = 0.5 (RH): 모든 λₙ > 0")

    # 다른 σ 값에서의 결과
    non_rh_positive = []
    non_rh_negative = []

    for sigma, result in sigma_analysis.items():
        if sigma != 0.5:
            if result['all_positive']:
                non_rh_positive.append(sigma)
            else:
                non_rh_negative.append(sigma)

    if non_rh_negative:
        print(f"\n✗ σ ≠ 0.5: 일부 λₙ ≤ 0 발견!")
        print(f"   음수 발생 σ 값: {non_rh_negative}")
        print("\n→ RH 가정이 필수적!")
        print("→ RH 없이 λₙ > 0을 보이는 것은 매우 어려움")
    else:
        print(f"\n⚠ σ ≠ 0.5: 테스트 범위에서는 양수")
        print("   하지만 이것은 유한 검증일 뿐...")

    print()
    print("=" * 70)
    print("결론: RH 독립 증명의 장애물")
    print("=" * 70)
    print()
    print("1. 점근 공식의 약화")
    print("   - RH 하에: O(√n) 오차")
    print("   - RH 없이: O(n) 오차")
    print("   - O(n) 오차는 주요 항을 압도할 수 있음")
    print()
    print("2. 영점 위치 민감성")
    print("   - σ ≠ 0.5일 때 음수 기여 가능")
    print("   - Critical line이 양수성에 결정적")
    print()
    print("3. 구조적 장애")
    print("   - 음수 기여 항의 존재")
    print("   - RH 없이 양수 기여 우세를 보이기 어려움")
    print()
    print("→ RH 독립 증명은 현재 방법론으로는 불가능")
    print("→ 새로운 접근이 필요!")
    print()

if __name__ == '__main__':
    main()
