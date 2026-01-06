#!/usr/bin/env python3
"""
Session 03: Zero Spacing Analysis (Phase 1)
영점 간격 통계 분석 - 기본 간격 분석

연속 영점 간격을 계산하고 정규화하여 분포를 분석합니다.
"""

import numpy as np
import json
import os
from mpmath import mp, zetazero
import matplotlib.pyplot as plt
from datetime import datetime

# 고정밀도 설정
mp.dps = 25

def compute_zeros(n, start=1):
    """리만 제타 함수의 비자명 영점 계산"""
    print(f"Computing {n} zeros starting from index {start}...")
    zeros = []
    for i in range(start, start + n):
        z = zetazero(i)
        gamma = float(z.imag)
        zeros.append({
            'index': i,
            'height': gamma,
            'real_part': float(z.real)  # Should be 0.5 if RH is true
        })
        if i % 100 == 0:
            print(f"  Computed zero #{i}: γ = {gamma:.10f}")
    return zeros

def compute_spacings(zeros):
    """연속 영점 간격 계산: δₙ = γₙ₊₁ - γₙ"""
    spacings = []
    for i in range(len(zeros) - 1):
        delta = zeros[i+1]['height'] - zeros[i]['height']
        spacings.append({
            'index': i + 1,  # n-th spacing
            'gamma_n': zeros[i]['height'],
            'gamma_n_plus_1': zeros[i+1]['height'],
            'delta': delta
        })
    return spacings

def normalize_spacings(spacings):
    """
    정규화 간격 계산: δ̃ₙ = δₙ × (log(γₙ/2π)) / (2π)

    평균 간격이 1이 되도록 정규화합니다.
    리만 영점의 밀도: n(γ) = (1/2π) × log(γ/2π)
    따라서 평균 간격 ~ 2π/log(γ/2π)
    """
    normalized = []
    for s in spacings:
        gamma = s['gamma_n']
        delta = s['delta']

        # 정규화: 평균 간격이 1이 되도록
        # 영점 밀도 = log(γ/(2π))/(2π)
        # 평균 간격 = 2π/log(γ/(2π))
        # 정규화 간격 = δ × log(γ/(2π))/(2π)
        log_term = np.log(gamma / (2 * np.pi))
        normalized_delta = delta * log_term / (2 * np.pi)

        normalized.append({
            'index': s['index'],
            'gamma_n': gamma,
            'raw_delta': delta,
            'normalized_delta': normalized_delta
        })

    return normalized

def compute_statistics(normalized_spacings):
    """간격 통계 계산"""
    deltas = [s['normalized_delta'] for s in normalized_spacings]

    stats = {
        'count': len(deltas),
        'mean': float(np.mean(deltas)),
        'std': float(np.std(deltas)),
        'min': float(np.min(deltas)),
        'max': float(np.max(deltas)),
        'median': float(np.median(deltas)),
        'variance': float(np.var(deltas)),
        'skewness': float(compute_skewness(deltas)),
        'kurtosis': float(compute_kurtosis(deltas))
    }

    # 분위수
    percentiles = [5, 10, 25, 50, 75, 90, 95]
    for p in percentiles:
        stats[f'percentile_{p}'] = float(np.percentile(deltas, p))

    return stats

def compute_skewness(data):
    """왜도 계산"""
    n = len(data)
    mean = np.mean(data)
    std = np.std(data)
    return np.sum(((data - mean) / std) ** 3) / n

def compute_kurtosis(data):
    """첨도 계산 (excess kurtosis)"""
    n = len(data)
    mean = np.mean(data)
    std = np.std(data)
    return np.sum(((data - mean) / std) ** 4) / n - 3

def create_histogram(normalized_spacings, output_path):
    """간격 분포 히스토그램 생성"""
    deltas = [s['normalized_delta'] for s in normalized_spacings]

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # 1. 기본 히스토그램
    ax1 = axes[0, 0]
    n, bins, patches = ax1.hist(deltas, bins=50, density=True, alpha=0.7,
                                 color='steelblue', edgecolor='black')
    ax1.axvline(x=1.0, color='red', linestyle='--', linewidth=2, label='Mean = 1 (expected)')
    ax1.axvline(x=np.mean(deltas), color='green', linestyle='-', linewidth=2,
                label=f'Actual mean = {np.mean(deltas):.4f}')
    ax1.set_xlabel('Normalized Spacing (δ̃)', fontsize=12)
    ax1.set_ylabel('Probability Density', fontsize=12)
    ax1.set_title('Normalized Zero Spacing Distribution', fontsize=14)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. 원시 간격 히스토그램
    ax2 = axes[0, 1]
    raw_deltas = [s['raw_delta'] for s in normalized_spacings]
    ax2.hist(raw_deltas, bins=50, density=True, alpha=0.7, color='coral', edgecolor='black')
    ax2.set_xlabel('Raw Spacing (δ)', fontsize=12)
    ax2.set_ylabel('Probability Density', fontsize=12)
    ax2.set_title('Raw Zero Spacing Distribution', fontsize=14)
    ax2.grid(True, alpha=0.3)

    # 3. 높이별 간격 변화
    ax3 = axes[1, 0]
    heights = [s['gamma_n'] for s in normalized_spacings]
    ax3.scatter(heights, deltas, alpha=0.3, s=2, color='purple')
    ax3.axhline(y=1.0, color='red', linestyle='--', linewidth=1)

    # 이동 평균
    window = min(100, len(deltas) // 10)
    if window > 1:
        moving_avg = np.convolve(deltas, np.ones(window)/window, mode='valid')
        ax3.plot(heights[window//2:len(heights)-window//2+1], moving_avg,
                 color='orange', linewidth=2, label=f'Moving avg (window={window})')
        ax3.legend()

    ax3.set_xlabel('Zero Height (γ)', fontsize=12)
    ax3.set_ylabel('Normalized Spacing (δ̃)', fontsize=12)
    ax3.set_title('Spacing vs Height', fontsize=14)
    ax3.grid(True, alpha=0.3)

    # 4. Q-Q plot (정규분포와 비교)
    ax4 = axes[1, 1]
    from scipy import stats as scipy_stats
    scipy_stats.probplot(deltas, dist="norm", plot=ax4)
    ax4.set_title('Q-Q Plot (Normal Distribution)', fontsize=14)
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Histogram saved to {output_path}")

def save_results(zeros, normalized_spacings, statistics, output_dir):
    """결과 저장"""
    # 간격 데이터 저장
    spacings_file = os.path.join(output_dir, 'spacings_data.json')
    with open(spacings_file, 'w') as f:
        json.dump({
            'metadata': {
                'computed_at': datetime.now().isoformat(),
                'num_zeros': len(zeros),
                'num_spacings': len(normalized_spacings),
                'description': 'Normalized zero spacings for Riemann zeta function'
            },
            'statistics': statistics,
            'spacings': normalized_spacings[:1000]  # 처음 1000개만 저장 (크기 제한)
        }, f, indent=2)
    print(f"Spacings data saved to {spacings_file}")

    # 전체 정규화 간격 배열 저장
    all_spacings_file = os.path.join(output_dir, 'all_normalized_spacings.json')
    all_deltas = [s['normalized_delta'] for s in normalized_spacings]
    with open(all_spacings_file, 'w') as f:
        json.dump({
            'metadata': {
                'computed_at': datetime.now().isoformat(),
                'count': len(all_deltas)
            },
            'normalized_spacings': all_deltas
        }, f, indent=2)
    print(f"All spacings saved to {all_spacings_file}")

def main():
    """Phase 1 메인 실행"""
    print("=" * 60)
    print("Session 03 - Phase 1: Basic Spacing Analysis")
    print("=" * 60)

    # 설정
    NUM_ZEROS = 2000  # 계산할 영점 수 (시간 제약으로 2000개)
    OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
    RESULTS_DIR = os.path.join(OUTPUT_DIR, 'results')
    FIGURES_DIR = os.path.join(OUTPUT_DIR, 'figures')

    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(FIGURES_DIR, exist_ok=True)

    # 1. 영점 계산
    print("\n[Step 1] Computing Riemann zeros...")
    zeros = compute_zeros(NUM_ZEROS)

    # 2. 간격 계산
    print("\n[Step 2] Computing spacings...")
    spacings = compute_spacings(zeros)
    print(f"  Computed {len(spacings)} spacings")

    # 3. 정규화
    print("\n[Step 3] Normalizing spacings...")
    normalized = normalize_spacings(spacings)

    # 4. 통계 계산
    print("\n[Step 4] Computing statistics...")
    statistics = compute_statistics(normalized)

    print("\n" + "-" * 40)
    print("Statistics Summary:")
    print("-" * 40)
    print(f"  Count: {statistics['count']}")
    print(f"  Mean: {statistics['mean']:.6f} (expected: 1.0)")
    print(f"  Std Dev: {statistics['std']:.6f}")
    print(f"  Min: {statistics['min']:.6f}")
    print(f"  Max: {statistics['max']:.6f}")
    print(f"  Median: {statistics['median']:.6f}")
    print(f"  Skewness: {statistics['skewness']:.6f}")
    print(f"  Kurtosis: {statistics['kurtosis']:.6f}")

    # 5. 히스토그램 생성
    print("\n[Step 5] Creating histogram...")
    create_histogram(normalized, os.path.join(FIGURES_DIR, 'spacing_histogram.png'))

    # 6. 결과 저장
    print("\n[Step 6] Saving results...")
    save_results(zeros, normalized, statistics, RESULTS_DIR)

    print("\n" + "=" * 60)
    print("Phase 1 Complete!")
    print("=" * 60)

    # 성공 기준 검증
    print("\n[Validation]")
    mean_check = abs(statistics['mean'] - 1.0) < 0.1
    print(f"  Mean ≈ 1: {'PASS' if mean_check else 'FAIL'} ({statistics['mean']:.6f})")

    return {
        'zeros': zeros,
        'normalized_spacings': normalized,
        'statistics': statistics
    }

if __name__ == "__main__":
    results = main()
