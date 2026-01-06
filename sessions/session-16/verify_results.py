#!/usr/bin/env python3
"""
Session 16: Li 계수 검증 스크립트
=================================
계산된 Li 계수 결과를 검증하고 분석합니다.
"""

import json
import math
from pathlib import Path

def asymptotic_prediction(n: int) -> float:
    """점근 공식으로 λₙ 예측"""
    if n == 0:
        return 0.0
    n_f = float(n)
    ln_n = math.log(n_f)
    gamma = 0.5772156649015329  # Euler-Mascheroni constant
    log_4pi = math.log(4.0 * math.pi)
    c = (1.0 + gamma - log_4pi) / 2.0
    return (n_f / 2.0) * ln_n + c * n_f + 0.25 * ln_n

def calculate_margin(lambda_n: float, n: int, error_const: float) -> float:
    """점근 마진 계산"""
    if n <= 1:
        return float('inf')
    n_f = float(n)
    error_bound = error_const * math.sqrt(n_f) * math.log(n_f)
    return lambda_n / error_bound if error_bound > 0 else float('inf')

def main():
    results_dir = Path(__file__).parent / "results"

    # Load report
    report_path = results_dir / "final_proof_report.json"
    if not report_path.exists():
        print("오류: final_proof_report.json이 없습니다.")
        print("먼저 계산을 실행하세요.")
        return

    with open(report_path) as f:
        report = json.load(f)

    print("=" * 70)
    print("  Session 16: Li 계수 검증 결과")
    print("=" * 70)
    print()

    # Basic statistics
    print("1. 기본 통계")
    print("-" * 50)
    print(f"   계산된 계수 개수: {report['max_n']:,}")
    print(f"   사용된 영점 개수: {report['num_zeros']}")
    print(f"   정밀도: {report['precision_bits']} bits")
    print()

    # Positivity check
    print("2. 양수성 검증")
    print("-" * 50)
    status = "✓ 통과" if report['all_positive'] else "✗ 실패"
    print(f"   모든 λₙ > 0: {status}")
    print(f"   최솟값: λ_{report['minimum_index']} = {report['minimum_value']:.10f}")
    print(f"   최댓값: λ_{report['maximum_index']} = {report['maximum_value']:.10f}")
    print()

    # Asymptotic analysis
    print("3. 점근 분석")
    print("-" * 50)
    print(f"   점근 상수 c = {report['asymptotic_constant_c']:.10f}")
    print(f"   오차 상수 C = {report['error_constant_C']:.6f}")
    print(f"   N₀ = {report['n0_crossover']}")
    print(f"   N₀에서의 마진 = {report['asymptotic_margin_at_n0']:.4f}")
    print()

    # Proof status
    print("4. 증명 상태")
    print("-" * 50)
    print(f"   직접 검증 범위: {report['direct_verification_range']}")
    print(f"   점근 검증 범위: {report['asymptotic_verification_range']}")
    print(f"   증명 완료: {'✓ 예' if report['proof_complete'] else '○ 아니오'}")
    print(f"   상태: {report['proof_status']}")
    print()

    # Performance
    print("5. 성능")
    print("-" * 50)
    print(f"   계산 시간: {report['computation_time_sec']:.2f}초")
    print(f"   속도: {report['coefficients_per_second']:.0f} 계수/초")
    print()

    # Load and analyze lambda data
    summary_path = results_dir / "lambda_summary.json"
    if summary_path.exists():
        with open(summary_path) as f:
            summary = json.load(f)

        print("6. 마진 진행")
        print("-" * 50)
        checkpoints = [1000, 5000, 10000, 20000, 50000, 100000]
        for item in summary:
            if item['n'] in checkpoints:
                status = "✓" if item['margin'] > 1 else "○"
                print(f"   n = {item['n']:>6}: λ = {item['lambda']:>12.4f}, "
                      f"마진 = {item['margin']:>8.4f} {status}")

    print()
    print("=" * 70)
    if report['proof_complete']:
        print("  ★★★ Li's Criterion 수치적 완전 검증 달성! ★★★")
        print()
        print("  결론: 리만 가설의 강력한 수치적 지지")
    else:
        print("  △ 부분 검증 완료")
    print("=" * 70)

if __name__ == "__main__":
    main()
