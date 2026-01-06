"""
Session 09 Phase 4: 확장 Li 계수 계산

1000개의 Li 계수를 계산하여 양수성 패턴을 확장 검증
"""

from mpmath import mp, zetazero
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
    Li 계수 계산
    λₙ = Σ [1 - (1 - 1/ρ)ⁿ]
    """
    total = mp.mpf(0)

    for k in range(1, num_zeros + 1):
        rho = get_zetazero(k)
        term = 1 - 1/rho
        contribution = 1 - term**n
        total += contribution.real * 2  # 켤레쌍

    return float(total)

def compute_extended_li_coefficients(max_n=1000, num_zeros=500, checkpoint_interval=100):
    """
    확장 Li 계수 계산 (최대 1000개)

    Args:
        max_n: 계산할 최대 n 값
        num_zeros: 사용할 영점의 개수
        checkpoint_interval: 중간 저장 간격
    """
    results = []

    print("=" * 70)
    print(f"확장 Li 계수 계산: n = 1 ~ {max_n}")
    print("=" * 70)
    print(f"영점 개수: {num_zeros}")
    print(f"정밀도: {mp.dps} decimal places")
    print()

    # 영점 캐싱
    print("영점 캐싱 중...")
    cache_start = time.time()
    for k in range(1, num_zeros + 1):
        get_zetazero(k)
        if k % 100 == 0:
            print(f"  {k}/{num_zeros} 영점 캐싱 완료")
    cache_time = time.time() - cache_start
    print(f"영점 캐싱 완료! (소요 시간: {cache_time:.2f}초)\n")

    # Li 계수 계산
    print("Li 계수 계산 중...")
    start_time = time.time()

    for n in range(1, max_n + 1):
        lambda_n = li_coefficient_via_zeros(n, num_zeros)

        results.append({
            'n': n,
            'lambda_n': lambda_n,
            'positive': lambda_n > 0
        })

        # 진행 상황 출력
        if n % checkpoint_interval == 0:
            elapsed = time.time() - start_time
            rate = n / elapsed
            eta = (max_n - n) / rate if rate > 0 else 0

            status = '✓' if lambda_n > 0 else '✗'
            print(f"  n={n:4d}: λₙ = {lambda_n:15.6f} {status} "
                  f"[{elapsed:.1f}s, ETA: {eta:.1f}s]")

            # 중간 저장
            if n % (checkpoint_interval * 2) == 0:
                save_checkpoint(results, n)

    total_time = time.time() - start_time
    print(f"\n계산 완료! (총 소요 시간: {total_time:.2f}초)")
    print(f"평균 계산 속도: {len(results)/total_time:.2f} coefficients/sec")

    return results

def save_checkpoint(results, n):
    """중간 결과 저장"""
    checkpoint_dir = Path(__file__).parent / 'results'
    checkpoint_path = checkpoint_dir / f'li_checkpoint_{n}.json'

    with open(checkpoint_path, 'w', encoding='utf-8') as f:
        json.dump({'n': n, 'coefficients': results}, f, indent=2)

    print(f"    → 체크포인트 저장: {checkpoint_path.name}")

def analyze_extended_results(results):
    """확장 결과 분석"""
    print("\n" + "=" * 70)
    print("확장 결과 분석")
    print("=" * 70)

    n_values = [r['n'] for r in results]
    lambda_values = [r['lambda_n'] for r in results]

    # 양수성 검증
    all_positive = all(r['positive'] for r in results)
    negative_count = sum(1 for r in results if not r['positive'])

    print(f"\n총 계산된 계수: {len(results)}")
    print(f"모든 λₙ > 0: {all_positive} {'✓' if all_positive else '✗'}")

    if not all_positive:
        print(f"음수/영 개수: {negative_count}")
        negative_indices = [r['n'] for r in results if not r['positive']]
        print(f"음수 인덱스: {negative_indices[:10]}...")  # 처음 10개만

    # 통계
    min_lambda = min(lambda_values)
    max_lambda = max(lambda_values)
    min_n = [r['n'] for r in results if r['lambda_n'] == min_lambda][0]
    max_n = [r['n'] for r in results if r['lambda_n'] == max_lambda][0]

    print(f"\n최솟값: λ_{min_n} = {min_lambda:.10f}")
    print(f"최댓값: λ_{max_n} = {max_lambda:.10f}")

    # 점근 비율 분석 (큰 n에 대해)
    if len(results) >= 100:
        # n >= 100인 경우의 평균 비율
        large_n_ratios = []
        for r in results[99:]:  # n >= 100
            n = r['n']
            lambda_n = r['lambda_n']
            theoretical = 0.5 * n * np.log(n)
            if theoretical > 0:
                ratio = lambda_n / theoretical
                large_n_ratios.append(ratio)

        if large_n_ratios:
            mean_ratio = np.mean(large_n_ratios)
            std_ratio = np.std(large_n_ratios)
            print(f"\n점근 비율 (n ≥ 100):")
            print(f"  평균: {mean_ratio:.6f}")
            print(f"  표준편차: {std_ratio:.6f}")

            if mean_ratio > 0.9:
                print(f"  ✓ 점근 공식과 잘 수렴합니다!")

    return {
        'all_positive': all_positive,
        'negative_count': negative_count,
        'min_lambda': min_lambda,
        'max_lambda': max_lambda,
        'min_n': min_n,
        'max_n': max_n
    }

def save_extended_results(results, analysis, output_dir):
    """확장 결과 저장"""
    output_path = Path(output_dir) / 'li_extended.json'

    data = {
        'metadata': {
            'session': '09',
            'phase': '4',
            'topic': 'Extended Li Coefficients',
            'num_coefficients': len(results),
            'num_zeros_used': 500,
            'precision': mp.dps
        },
        'coefficients': results,
        'analysis': analysis
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n결과 저장: {output_path}")
    return output_path

def main():
    """메인 실행 함수"""
    print("=" * 70)
    print("Session 09 Phase 4: 확장 Li 계수 계산")
    print("=" * 70)
    print()

    # 확장 계산 (1000개)
    results = compute_extended_li_coefficients(max_n=1000, num_zeros=500, checkpoint_interval=100)

    # 분석
    analysis = analyze_extended_results(results)

    # 저장
    output_dir = Path(__file__).parent / 'results'
    save_extended_results(results, analysis, output_dir)

    # 결론
    print("\n" + "=" * 70)
    print("결론")
    print("=" * 70)

    if analysis['all_positive']:
        print("✓ 첫 1000개 Li 계수가 모두 양수입니다!")
        print("✓ Li's Criterion이 더 넓은 범위에서 만족됩니다.")
        print("✓ RH를 지지하는 더 강력한 수치적 증거입니다.")
    else:
        print(f"✗ {analysis['negative_count']}개의 음수/영 계수 발견")
        print("✗ Li's Criterion 위배 가능성")

    print()

if __name__ == '__main__':
    main()
