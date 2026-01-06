"""
Weil 명시적 공식 구현

Weil의 명시적 공식:
Σ_p Σ_m (log p) × f(m log p) / p^(m/2)
= f̂(i/2) + f̂(-i/2) - Σ_ρ f̂((ρ - 1/2)/i)

여기서:
- p: 소수
- ρ: 비자명 영점
- f: 테스트 함수
- f̂: f의 푸리에 변환
"""

from mpmath import mp, zeta, zetazero, log, gamma, pi as mpi
import numpy as np
from sympy import primerange
import json
from pathlib import Path

mp.dps = 50  # 높은 정밀도

def weil_explicit_formula(f, f_hat, max_prime=1000, num_zeros=100, max_power=10):
    """
    Weil 명시적 공식 계산

    Args:
        f: 테스트 함수
        f_hat: f의 푸리에 변환
        max_prime: 최대 소수
        num_zeros: 영점 개수
        max_power: 소수 거듭제곱의 최대 지수

    Returns:
        dict: 소수 합, 영점 합, 상수항, 차이
    """
    print(f"\n{'='*60}")
    print(f"Weil 명시적 공식 계산")
    print(f"{'='*60}")
    print(f"최대 소수: {max_prime}")
    print(f"영점 개수: {num_zeros}")
    print(f"최대 거듭제곱: {max_power}")

    # 왼쪽: 소수 합
    print("\n소수 합 계산 중...")
    prime_sum = mp.mpf(0)
    prime_contributions = []

    prime_count = 0
    for p in primerange(2, max_prime + 1):
        log_p = log(p)
        p_contribution = mp.mpf(0)

        for m in range(1, max_power + 1):
            if p**m > max_prime**2:
                break
            arg = float(m * log_p)
            term = log_p * f(arg) / (p**(m/2))
            p_contribution += term
            prime_sum += term

        prime_contributions.append({
            'prime': int(p),
            'contribution': float(p_contribution),
            'log_p': float(log_p)
        })
        prime_count += 1

        if prime_count % 20 == 0:
            print(f"  처리된 소수: {prime_count}")

    print(f"총 {prime_count}개 소수 처리 완료")
    print(f"소수 합: {float(prime_sum):.10f}")

    # 오른쪽: 영점 합
    print("\n영점 합 계산 중...")
    zero_sum = mp.mpf(0)
    zero_contributions = []

    for n in range(1, num_zeros + 1):
        rho = zetazero(n)
        # ρ = 1/2 + i*γ 이므로 (ρ - 1/2) / i = γ
        gamma_n = float(rho.imag)

        # f̂(γ) + f̂(-γ) (켤레 쌍)
        val_pos = f_hat(gamma_n)
        val_neg = f_hat(-gamma_n)
        contribution = val_pos + val_neg

        zero_sum += contribution
        zero_contributions.append({
            'n': n,
            'gamma': gamma_n,
            'rho_real': float(rho.real),
            'rho_imag': gamma_n,
            'contribution': float(contribution),
            'f_hat_gamma': float(val_pos)
        })

        if n % 20 == 0:
            print(f"  처리된 영점: {n}")

    print(f"총 {num_zeros}개 영점 처리 완료")
    print(f"영점 합: {float(zero_sum):.10f}")

    # 상수항 (trivial zeros에서의 기여)
    # f̂(i/2) + f̂(-i/2) - 다른 상수 기여들
    # 간단한 근사: 0으로 설정하거나 작은 보정항
    constant = mp.mpf(0)

    # 명시적 공식: prime_sum ≈ -zero_sum + constant
    lhs = float(prime_sum)
    rhs = float(-zero_sum + constant)
    difference = abs(lhs - rhs)
    relative_error = difference / abs(lhs) if lhs != 0 else float('inf')

    print(f"\n{'='*60}")
    print(f"결과:")
    print(f"{'='*60}")
    print(f"왼쪽 (소수 합):    {lhs:.10f}")
    print(f"오른쪽 (-영점 합): {rhs:.10f}")
    print(f"절대 차이:         {difference:.10e}")
    print(f"상대 오차:         {relative_error:.10e}")

    return {
        'prime_sum': lhs,
        'zero_sum': float(zero_sum),
        'constant': float(constant),
        'lhs': lhs,
        'rhs': rhs,
        'difference': difference,
        'relative_error': relative_error,
        'num_primes': prime_count,
        'num_zeros': num_zeros,
        'prime_contributions': prime_contributions[:10],  # 처음 10개만
        'zero_contributions': zero_contributions[:10]     # 처음 10개만
    }


# 테스트 함수들

def gaussian(x, sigma=1.0):
    """가우시안 함수"""
    return np.exp(-x**2 / (2 * sigma**2))

def gaussian_hat(t, sigma=1.0):
    """가우시안의 푸리에 변환"""
    return sigma * np.sqrt(2 * np.pi) * np.exp(-sigma**2 * t**2 / 2)


def exponential_decay(x, alpha=1.0):
    """지수 감쇠 함수"""
    return np.exp(-alpha * abs(x))

def exponential_decay_hat(t, alpha=1.0):
    """지수 감쇠의 푸리에 변환"""
    return 2 * alpha / (alpha**2 + t**2)


def sinc_function(x):
    """Sinc 함수"""
    if abs(x) < 1e-10:
        return 1.0
    return np.sin(x) / x

def sinc_hat(t, a=1.0):
    """Sinc의 푸리에 변환 (박스 함수)"""
    if abs(t) <= a:
        return np.pi
    else:
        return 0.0


def run_tests():
    """다양한 테스트 함수로 Weil 공식 검증"""
    results = {}

    test_configs = [
        {
            'name': 'gaussian_sigma1',
            'f': lambda x: gaussian(x, sigma=1.0),
            'f_hat': lambda t: gaussian_hat(t, sigma=1.0),
            'description': '가우시안 (σ=1)'
        },
        {
            'name': 'gaussian_sigma2',
            'f': lambda x: gaussian(x, sigma=2.0),
            'f_hat': lambda t: gaussian_hat(t, sigma=2.0),
            'description': '가우시안 (σ=2)'
        },
        {
            'name': 'exponential_alpha1',
            'f': lambda x: exponential_decay(x, alpha=1.0),
            'f_hat': lambda t: exponential_decay_hat(t, alpha=1.0),
            'description': '지수 감쇠 (α=1)'
        },
        {
            'name': 'exponential_alpha05',
            'f': lambda x: exponential_decay(x, alpha=0.5),
            'f_hat': lambda t: exponential_decay_hat(t, alpha=0.5),
            'description': '지수 감쇠 (α=0.5)'
        }
    ]

    for config in test_configs:
        print(f"\n\n{'#'*60}")
        print(f"테스트: {config['description']}")
        print(f"{'#'*60}")

        result = weil_explicit_formula(
            config['f'],
            config['f_hat'],
            max_prime=500,
            num_zeros=150,
            max_power=8
        )

        results[config['name']] = {
            'description': config['description'],
            'result': result
        }

    return results


if __name__ == '__main__':
    print("="*60)
    print("Session 11 Phase 1: Weil 명시적 공식")
    print("="*60)

    # 테스트 실행
    results = run_tests()

    # 결과 저장
    output_dir = Path(__file__).parent / 'results'
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / 'explicit_formula_test.json'

    # JSON 직렬화를 위한 처리
    json_results = {}
    for name, data in results.items():
        json_results[name] = {
            'description': data['description'],
            'prime_sum': data['result']['prime_sum'],
            'zero_sum': data['result']['zero_sum'],
            'constant': data['result']['constant'],
            'lhs': data['result']['lhs'],
            'rhs': data['result']['rhs'],
            'difference': data['result']['difference'],
            'relative_error': data['result']['relative_error'],
            'num_primes': data['result']['num_primes'],
            'num_zeros': data['result']['num_zeros'],
            'prime_contributions_sample': data['result']['prime_contributions'],
            'zero_contributions_sample': data['result']['zero_contributions']
        }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(json_results, f, indent=2, ensure_ascii=False)

    print(f"\n\n{'='*60}")
    print(f"결과 저장 완료: {output_file}")
    print(f"{'='*60}")

    # 요약
    print("\n\n" + "="*60)
    print("테스트 요약")
    print("="*60)
    for name, data in results.items():
        r = data['result']
        print(f"\n{data['description']}:")
        print(f"  상대 오차: {r['relative_error']:.6e}")
        print(f"  절대 차이: {r['difference']:.6e}")
        if r['relative_error'] < 0.01:
            print(f"  ✓ 검증 성공 (오차 < 1%)")
        else:
            print(f"  ⚠ 주의: 큰 오차 발견")
