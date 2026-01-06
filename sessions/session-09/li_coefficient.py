"""
Session 09: Li's Criterion - Li 계수 계산

Li 계수 λₙ을 계산하고 양수 조건을 검증합니다.

Li's Criterion:
    RH ⟺ ∀n ≥ 1: λₙ > 0

여기서 λₙ = Σ_ρ [1 - (1 - 1/ρ)ⁿ]
(합은 모든 비자명 영점에 대해)
"""

from mpmath import mp, zetazero, zeta, log, gamma, pi
import numpy as np
import json
from pathlib import Path
import time

# 정밀도 설정
mp.dps = 50

# 영점 캐시
_zero_cache = {}

def get_zetazero(k):
    """영점을 캐시하여 재사용"""
    if k not in _zero_cache:
        _zero_cache[k] = zetazero(k)
    return _zero_cache[k]

def li_coefficient_via_zeros(n, num_zeros=500):
    """
    Li 계수 (영점 공식):
    λₙ = Σ [1 - (1 - 1/ρ)ⁿ]

    여기서 합은 모든 비자명 영점 ρ에 대해

    Args:
        n: Li 계수의 인덱스
        num_zeros: 사용할 영점의 개수 (기본값: 500)

    Returns:
        float: λₙ 값
    """
    total = mp.mpf(0)

    for k in range(1, num_zeros + 1):
        rho = get_zetazero(k)
        # (1 - 1/ρ)
        term = 1 - 1/rho
        # 1 - (1 - 1/ρ)^n
        contribution = 1 - term**n
        # ρ와 ρ̄ 모두 포함 (실수부만 취함)
        total += contribution.real * 2  # 켤레쌍

    return float(total)


def compute_li_coefficients(max_n=100, num_zeros=500, verbose=True):
    """
    첫 max_n개의 Li 계수를 계산합니다.

    Args:
        max_n: 계산할 최대 n 값
        num_zeros: 사용할 영점의 개수
        verbose: 진행 상황 출력 여부

    Returns:
        list: Li 계수 딕셔너리 리스트
    """
    results = []

    if verbose:
        print(f"Li 계수 계산 시작: n = 1 ~ {max_n}, {num_zeros}개 영점 사용\n")
        print("영점 캐싱 중...")
        # 영점 미리 캐싱
        for k in range(1, num_zeros + 1):
            get_zetazero(k)
            if k % 100 == 0:
                print(f"  {k}/{num_zeros} 영점 캐싱 완료")
        print("영점 캐싱 완료!\n")

    start_time = time.time()

    for n in range(1, max_n + 1):
        lambda_n = li_coefficient_via_zeros(n, num_zeros)

        results.append({
            'n': n,
            'lambda_n': lambda_n,
            'positive': lambda_n > 0
        })

        if verbose and (n % 5 == 0 or n <= 5):
            status = '✓' if lambda_n > 0 else '✗'
            print(f"  λ_{n:3d} = {lambda_n:15.10f}  {status}")

    elapsed = time.time() - start_time

    if verbose:
        print(f"\n계산 완료 (소요 시간: {elapsed:.2f}초)")

    return results


def verify_positivity(results):
    """
    모든 Li 계수가 양수인지 검증합니다.

    Args:
        results: Li 계수 결과 리스트

    Returns:
        dict: 검증 결과
    """
    all_positive = all(r['positive'] for r in results)
    negative_indices = [r['n'] for r in results if not r['positive']]
    zero_indices = [r['n'] for r in results if r['lambda_n'] == 0]

    min_lambda = min(r['lambda_n'] for r in results)
    max_lambda = max(r['lambda_n'] for r in results)

    return {
        'all_positive': all_positive,
        'negative_indices': negative_indices,
        'zero_indices': zero_indices,
        'total_computed': len(results),
        'min_lambda': min_lambda,
        'max_lambda': max_lambda,
        'min_at_n': [r['n'] for r in results if r['lambda_n'] == min_lambda][0],
        'max_at_n': [r['n'] for r in results if r['lambda_n'] == max_lambda][0]
    }


def save_results(results, verification, output_dir, num_zeros=500):
    """
    결과를 JSON 파일로 저장합니다.
    """
    output_path = Path(output_dir) / 'li_coefficients.json'

    data = {
        'metadata': {
            'session': '09',
            'topic': "Li's Criterion",
            'num_coefficients': len(results),
            'num_zeros_used': num_zeros,
            'precision': mp.dps
        },
        'coefficients': results,
        'verification': verification
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n결과 저장: {output_path}")
    return output_path


def main():
    """메인 실행 함수"""
    print("=" * 70)
    print("Session 09: Li's Criterion - Li 계수 계산")
    print("=" * 70)
    print()

    # Phase 1: Li 계수 계산
    print("Phase 1: Li 계수 계산 (첫 100개)")
    print("-" * 70)

    # 100개 계산
    num_zeros = 500
    results = compute_li_coefficients(max_n=100, num_zeros=num_zeros, verbose=True)

    # 양수 검증
    print("\n" + "=" * 70)
    print("양수 검증 (Positivity Check)")
    print("=" * 70)

    verification = verify_positivity(results)

    print(f"\n총 계산된 계수: {verification['total_computed']}")
    print(f"모든 λₙ > 0: {verification['all_positive']} {'✓' if verification['all_positive'] else '✗'}")

    if not verification['all_positive']:
        print(f"음수 인덱스: {verification['negative_indices']}")
    if verification['zero_indices']:
        print(f"영 인덱스: {verification['zero_indices']}")

    print(f"\n최솟값: λ_{verification['min_at_n']} = {verification['min_lambda']:.10f}")
    print(f"최댓값: λ_{verification['max_at_n']} = {verification['max_lambda']:.10f}")

    # 결과 저장
    output_dir = Path(__file__).parent / 'results'
    save_results(results, verification, output_dir, num_zeros)

    # Li's Criterion 결론
    print("\n" + "=" * 70)
    print("Li's Criterion: RH ⟺ ∀n ≥ 1: λₙ > 0")
    print("=" * 70)

    if verification['all_positive']:
        print("✓ 첫 100개 Li 계수가 모두 양수입니다.")
        print("✓ Li's Criterion이 첫 100개 항에 대해 만족됩니다.")
        print("✓ 이는 RH를 지지하는 수치적 증거입니다.")
    else:
        print("✗ 일부 Li 계수가 음수 또는 영입니다.")
        print("✗ Li's Criterion 위배 → RH 반증")

    print()


if __name__ == '__main__':
    main()
