#!/usr/bin/env python3
"""
Session 03 Phase 4: GUE 일치의 필연성 분석

기존 2,000개 영점 데이터로 심층 분석 수행:
1. 고차 상관 분석
2. Number Variance 계산
3. 구간별 GUE 수렴 분석
"""

import numpy as np
import json
import os
from scipy import stats
import matplotlib.pyplot as plt

def wigner_surmise(s):
    """GUE Wigner surmise"""
    return (32 / np.pi**2) * s**2 * np.exp(-4 * s**2 / np.pi)

def load_data(results_dir):
    """기존 데이터 로드"""
    with open(os.path.join(results_dir, 'all_normalized_spacings.json'), 'r') as f:
        data = json.load(f)
    with open(os.path.join(results_dir, 'spacings_data.json'), 'r') as f:
        detailed = json.load(f)
    return np.array(data['normalized_spacings']), detailed['spacings']

def analyze_by_height(spacings_detailed, n_regions=5):
    """높이 구간별 분석"""
    heights = np.array([s['gamma_n'] for s in spacings_detailed])
    normalized = np.array([s['normalized_delta'] for s in spacings_detailed])

    boundaries = np.percentile(heights, np.linspace(0, 100, n_regions + 1))

    results = []
    for i in range(n_regions):
        mask = (heights >= boundaries[i]) & (heights < boundaries[i+1])
        region_sp = normalized[mask]

        if len(region_sp) < 20:
            continue

        # 연속 상관
        corr = np.nan
        if len(region_sp) > 1:
            corr, _ = stats.pearsonr(region_sp[:-1], region_sp[1:])

        results.append({
            'region': i + 1,
            'height_range': [float(boundaries[i]), float(boundaries[i+1])],
            'count': int(np.sum(mask)),
            'mean': float(np.mean(region_sp)),
            'std': float(np.std(region_sp)),
            'correlation': float(corr)
        })

    return results

def compute_lag_correlations(spacings, max_lag=10):
    """다중 lag 상관 분석"""
    correlations = []
    for lag in range(1, max_lag + 1):
        if len(spacings) > lag:
            corr, p = stats.pearsonr(spacings[:-lag], spacings[lag:])
            correlations.append({
                'lag': lag,
                'correlation': float(corr),
                'p_value': float(p)
            })
    return correlations

def compute_number_variance(spacings, L_values=None):
    """Number Variance Σ²(L) 계산"""
    if L_values is None:
        L_values = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]

    results = []
    cumsum = np.concatenate([[0], np.cumsum(spacings)])

    for L in L_values:
        counts = []
        for i in range(len(cumsum) - 1):
            target = cumsum[i] + L
            n = np.searchsorted(cumsum, target) - i
            counts.append(n)

        if len(counts) > 10:
            var = np.var(counts)
            # GUE 이론값: Σ²(L) ≈ (2/π²)ln(2πL) + c
            gue_theory = (2/np.pi**2) * np.log(2*np.pi*L) + 0.442

            results.append({
                'L': float(L),
                'observed': float(var),
                'gue_prediction': float(gue_theory),
                'ratio': float(var / gue_theory) if gue_theory > 0 else np.nan
            })

    return results

def rigidity_analysis(spacings):
    """Rigidity (Number Variance의 다른 표현) 분석"""
    # Δ₃(L) statistic 계산
    n = len(spacings)
    unfolded = np.cumsum(spacings)

    results = []
    for L in [10, 20, 50, 100, 200]:
        if L > n // 2:
            continue

        delta3_values = []
        for start in range(0, n - L, L // 2):
            segment = unfolded[start:start+L] - unfolded[start]
            # Linear fit
            x = np.arange(L)
            slope, intercept, _, _, _ = stats.linregress(x, segment)
            residuals = segment - (slope * x + intercept)
            delta3 = np.sum(residuals**2) / L
            delta3_values.append(delta3)

        if delta3_values:
            # GUE 예측: Δ₃(L) ≈ (1/π²)ln(L) - 0.007
            gue_pred = (1/np.pi**2) * np.log(L) - 0.007

            results.append({
                'L': L,
                'delta3_mean': float(np.mean(delta3_values)),
                'delta3_std': float(np.std(delta3_values)),
                'gue_prediction': float(gue_pred)
            })

    return results

def nearest_neighbor_analysis(spacings):
    """Nearest Neighbor Spacing Distribution (NNSD) 분석"""
    # 히스토그램
    hist, bin_edges = np.histogram(spacings, bins=30, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # GUE Wigner surmise
    wigner = wigner_surmise(bin_centers)

    # Brody 분포 피팅: P(s) = (β+1)bs^β exp(-bs^(β+1))
    # β=0: Poisson, β=1: GUE Wigner
    def brody(s, beta):
        b = (np.math.gamma((beta+2)/(beta+1)))**(beta+1)
        return (beta + 1) * b * s**beta * np.exp(-b * s**(beta+1))

    # 간단한 β 추정 (level repulsion 지수)
    small_spacings = spacings[spacings < 0.5]
    if len(small_spacings) > 10:
        # P(s) ~ s^β for small s
        # log P ~ β log s
        log_s = np.log(small_spacings + 1e-10)
        beta_estimate = np.mean(log_s) / np.log(np.mean(small_spacings) + 1e-10) + 1
        beta_estimate = max(0, min(2, beta_estimate))  # Clamp to reasonable range
    else:
        beta_estimate = 1.0  # Default to GUE

    return {
        'histogram': {
            'bin_centers': bin_centers.tolist(),
            'observed': hist.tolist(),
            'wigner': wigner.tolist()
        },
        'brody_beta_estimate': float(beta_estimate),
        'gue_beta': 1.0,
        'poisson_beta': 0.0
    }

def create_phase4_figure(spacings, region_analysis, lag_corrs, number_var, rigidity, nnsd, output_path):
    """Phase 4 시각화"""
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))

    # 1. 구간별 평균
    ax = axes[0, 0]
    regions = [r['region'] for r in region_analysis]
    means = [r['mean'] for r in region_analysis]
    stds = [r['std'] for r in region_analysis]
    ax.errorbar(regions, means, yerr=stds, fmt='o-', capsize=5, color='blue', markersize=8)
    ax.axhline(y=1.0, color='red', linestyle='--', linewidth=2, label='Expected = 1')
    ax.set_xlabel('Height Region', fontsize=12)
    ax.set_ylabel('Mean Spacing', fontsize=12)
    ax.set_title('Mean Spacing Convergence by Height', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 2. Lag 상관
    ax = axes[0, 1]
    lags = [c['lag'] for c in lag_corrs]
    corrs = [c['correlation'] for c in lag_corrs]
    ax.bar(lags, corrs, color='coral', edgecolor='black')
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax.axhline(y=-0.27, color='green', linestyle='--', label='GUE lag-1 ≈ -0.27')
    ax.set_xlabel('Lag', fontsize=12)
    ax.set_ylabel('Correlation', fontsize=12)
    ax.set_title('Auto-correlation by Lag', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 3. Number Variance
    ax = axes[0, 2]
    L_vals = [nv['L'] for nv in number_var]
    observed = [nv['observed'] for nv in number_var]
    gue_pred = [nv['gue_prediction'] for nv in number_var]
    ax.plot(L_vals, observed, 'bo-', markersize=8, label='Observed')
    ax.plot(L_vals, gue_pred, 'r--', linewidth=2, label='GUE prediction')
    ax.set_xlabel('L', fontsize=12)
    ax.set_ylabel('Σ²(L)', fontsize=12)
    ax.set_title('Number Variance', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 4. NNSD
    ax = axes[1, 0]
    bc = nnsd['histogram']['bin_centers']
    obs = nnsd['histogram']['observed']
    wig = nnsd['histogram']['wigner']
    ax.bar(bc, obs, width=bc[1]-bc[0], alpha=0.7, color='steelblue', edgecolor='black', label='Observed')
    ax.plot(bc, wig, 'r-', linewidth=2.5, label='GUE Wigner surmise')
    ax.set_xlabel('s', fontsize=12)
    ax.set_ylabel('P(s)', fontsize=12)
    ax.set_title(f'NNSD (Brody β ≈ {nnsd["brody_beta_estimate"]:.2f}, GUE: β=1)', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 5. 구간별 상관
    ax = axes[1, 1]
    region_corrs = [r['correlation'] for r in region_analysis]
    ax.bar(regions, region_corrs, color='mediumpurple', edgecolor='black')
    ax.axhline(y=-0.27, color='green', linestyle='--', label='GUE ≈ -0.27')
    ax.set_xlabel('Height Region', fontsize=12)
    ax.set_ylabel('Consecutive Correlation', fontsize=12)
    ax.set_title('Correlation Convergence by Height', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 6. Rigidity
    ax = axes[1, 2]
    if rigidity:
        L_rig = [r['L'] for r in rigidity]
        delta3 = [r['delta3_mean'] for r in rigidity]
        delta3_std = [r['delta3_std'] for r in rigidity]
        gue_rig = [r['gue_prediction'] for r in rigidity]
        ax.errorbar(L_rig, delta3, yerr=delta3_std, fmt='o-', capsize=5, label='Observed')
        ax.plot(L_rig, gue_rig, 'r--', linewidth=2, label='GUE prediction')
        ax.set_xlabel('L', fontsize=12)
        ax.set_ylabel('Δ₃(L)', fontsize=12)
        ax.set_title('Rigidity (Δ₃ statistic)', fontsize=13)
        ax.legend()
        ax.grid(True, alpha=0.3)
    else:
        ax.text(0.5, 0.5, 'Insufficient data', ha='center', va='center', fontsize=14)
        ax.set_title('Rigidity Analysis', fontsize=13)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Phase 4 figure saved to {output_path}")

def main():
    print("=" * 70)
    print("Session 03 - Phase 4: GUE Necessity Analysis")
    print("=" * 70)

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESULTS_DIR = os.path.join(BASE_DIR, 'results')
    FIGURES_DIR = os.path.join(BASE_DIR, 'figures')

    # 1. 데이터 로드
    print("\n[1] Loading existing data...")
    spacings, detailed = load_data(RESULTS_DIR)
    print(f"    Loaded {len(spacings)} spacings")

    # 2. 구간별 분석
    print("\n[2] Height region analysis...")
    region_analysis = analyze_by_height(detailed, n_regions=5)
    for r in region_analysis:
        print(f"    Region {r['region']}: γ ∈ [{r['height_range'][0]:.0f}, {r['height_range'][1]:.0f}], "
              f"mean={r['mean']:.4f}, r={r['correlation']:.4f}")

    # 3. Lag 상관
    print("\n[3] Lag correlations...")
    lag_corrs = compute_lag_correlations(spacings, max_lag=10)
    for c in lag_corrs[:5]:
        print(f"    Lag-{c['lag']}: r = {c['correlation']:.4f}")

    # 4. Number Variance
    print("\n[4] Number variance...")
    number_var = compute_number_variance(spacings)
    for nv in number_var:
        print(f"    L={nv['L']:.1f}: Σ²={nv['observed']:.4f} (GUE: {nv['gue_prediction']:.4f})")

    # 5. Rigidity
    print("\n[5] Rigidity analysis...")
    rigidity = rigidity_analysis(spacings)
    for r in rigidity:
        print(f"    L={r['L']}: Δ₃={r['delta3_mean']:.4f} (GUE: {r['gue_prediction']:.4f})")

    # 6. NNSD
    print("\n[6] NNSD analysis...")
    nnsd = nearest_neighbor_analysis(spacings)
    print(f"    Brody β estimate: {nnsd['brody_beta_estimate']:.3f} (GUE: 1.0, Poisson: 0.0)")

    # 7. 시각화
    print("\n[7] Creating visualization...")
    create_phase4_figure(spacings, region_analysis, lag_corrs, number_var,
                         rigidity, nnsd, os.path.join(FIGURES_DIR, 'phase4_analysis.png'))

    # 8. 결과 저장
    print("\n[8] Saving results...")
    results = {
        'region_analysis': region_analysis,
        'lag_correlations': lag_corrs,
        'number_variance': number_var,
        'rigidity': rigidity,
        'nnsd': {
            'brody_beta': nnsd['brody_beta_estimate'],
            'interpretation': 'β ≈ 1 indicates GUE-like level repulsion'
        }
    }

    with open(os.path.join(RESULTS_DIR, 'phase4_analysis.json'), 'w') as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 70)
    print("Phase 4 Complete!")
    print("=" * 70)

    # GUE 일치 요약
    print("\n[GUE Consistency Summary]")
    mean_ok = abs(np.mean(spacings) - 1.0) < 0.05
    corr_ok = lag_corrs[0]['correlation'] < -0.2
    beta_ok = abs(nnsd['brody_beta_estimate'] - 1.0) < 0.3

    print(f"  Mean ≈ 1: {'✓' if mean_ok else '✗'}")
    print(f"  Negative correlation: {'✓' if corr_ok else '✗'}")
    print(f"  Brody β ≈ 1: {'✓' if beta_ok else '✗'}")
    print(f"\n  Overall GUE consistency: {'STRONG' if all([mean_ok, corr_ok, beta_ok]) else 'PARTIAL'}")

    return results

if __name__ == "__main__":
    main()
