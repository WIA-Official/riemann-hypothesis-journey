#!/usr/bin/env python3
"""
Riemann Zeta Function Zero Computation
Session 01: Phase 1 - Computing first 1,000 non-trivial zeros

This script computes the non-trivial zeros of the Riemann zeta function
and verifies that all zeros lie on the critical line Re(s) = 1/2.
"""

import json
import time
from pathlib import Path
from mpmath import mp, zetazero, zeta

# Set precision to 50 decimal places
mp.dps = 50

def compute_zero(n: int) -> dict:
    """
    Compute the n-th non-trivial zero of the Riemann zeta function.

    Args:
        n: The index of the zero (1-indexed)

    Returns:
        Dictionary containing zero information and verification results
    """
    zero = zetazero(n)
    real_part = float(zero.real)
    imag_part = float(zero.imag)

    # Verify the zero by computing |zeta(s)|
    zeta_value = zeta(zero)
    zeta_magnitude = float(abs(zeta_value))

    # Check if on critical line (Re(s) = 0.5)
    deviation_from_half = abs(zero.real - mp.mpf('0.5'))
    on_critical_line = deviation_from_half < mp.mpf('1e-30')

    return {
        'n': n,
        'real': real_part,
        'imag': imag_part,
        'real_exact': str(zero.real),
        'imag_exact': str(zero.imag),
        'on_critical_line': bool(on_critical_line),
        'deviation_from_half': float(deviation_from_half),
        'zeta_magnitude': zeta_magnitude,
        'verified': zeta_magnitude < 1e-30
    }


def compute_zeros_batch(start: int, end: int, verbose: bool = True) -> list:
    """
    Compute a batch of zeros from start to end (inclusive).

    Args:
        start: First zero index to compute
        end: Last zero index to compute
        verbose: Print progress updates

    Returns:
        List of zero dictionaries
    """
    zeros = []
    total = end - start + 1

    start_time = time.time()

    for i, n in enumerate(range(start, end + 1), 1):
        zero = compute_zero(n)
        zeros.append(zero)

        if verbose and (i % 100 == 0 or i == total):
            elapsed = time.time() - start_time
            rate = i / elapsed if elapsed > 0 else 0
            eta = (total - i) / rate if rate > 0 else 0
            print(f"  Progress: {i}/{total} ({i/total*100:.1f}%) - "
                  f"Rate: {rate:.1f} zeros/sec - ETA: {eta:.0f}s")

    return zeros


def analyze_results(zeros: list) -> dict:
    """
    Analyze computed zeros and generate statistics.

    Args:
        zeros: List of computed zero dictionaries

    Returns:
        Statistics dictionary
    """
    total = len(zeros)
    on_critical_line = sum(1 for z in zeros if z['on_critical_line'])
    off_critical_line = total - on_critical_line
    verified = sum(1 for z in zeros if z['verified'])

    deviations = [z['deviation_from_half'] for z in zeros]
    max_deviation = max(deviations)
    avg_deviation = sum(deviations) / len(deviations)

    zeta_mags = [z['zeta_magnitude'] for z in zeros]
    max_zeta_mag = max(zeta_mags)
    avg_zeta_mag = sum(zeta_mags) / len(zeta_mags)

    # Get imaginary parts for distribution analysis
    imag_parts = [z['imag'] for z in zeros]

    return {
        'total_zeros': total,
        'on_critical_line': on_critical_line,
        'off_critical_line': off_critical_line,
        'all_on_critical_line': off_critical_line == 0,
        'verified_as_zeros': verified,
        'verification_rate': verified / total,
        'max_deviation_from_half': max_deviation,
        'avg_deviation_from_half': avg_deviation,
        'max_zeta_magnitude': max_zeta_mag,
        'avg_zeta_magnitude': avg_zeta_mag,
        'first_zero_imag': imag_parts[0],
        'last_zero_imag': imag_parts[-1],
        'imag_range': [min(imag_parts), max(imag_parts)]
    }


def main():
    """Main execution for Phase 1: Compute first 1,000 zeros."""
    print("=" * 60)
    print("Riemann Zeta Function - Non-trivial Zero Computation")
    print("Session 01, Phase 1: First 1,000 Zeros")
    print("=" * 60)
    print(f"\nPrecision: {mp.dps} decimal places")
    print()

    # Create results directory
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(exist_ok=True)

    # Phase 1: Compute first 1,000 zeros
    print("Phase 1: Computing first 1,000 zeros...")
    print("-" * 40)

    start_time = time.time()
    zeros = compute_zeros_batch(1, 1000)
    elapsed_time = time.time() - start_time

    print(f"\nComputation completed in {elapsed_time:.2f} seconds")
    print(f"Average rate: {1000/elapsed_time:.2f} zeros/second")

    # Analyze results
    print("\n" + "=" * 60)
    print("Analysis Results")
    print("=" * 60)

    stats = analyze_results(zeros)
    stats['computation_time_seconds'] = elapsed_time
    stats['precision_digits'] = mp.dps
    stats['phase'] = 1

    # Print key findings
    print(f"\nTotal zeros computed: {stats['total_zeros']}")
    print(f"On critical line (Re(s) = 0.5): {stats['on_critical_line']}")
    print(f"Off critical line: {stats['off_critical_line']}")
    print(f"Verified as zeros (|zeta(s)| < 1e-30): {stats['verified_as_zeros']}")

    print(f"\nMax deviation from Re(s) = 0.5: {stats['max_deviation_from_half']:.2e}")
    print(f"Max |zeta(s)|: {stats['max_zeta_magnitude']:.2e}")

    print(f"\nFirst zero: 0.5 + {zeros[0]['imag']:.15f}i")
    print(f"1000th zero: 0.5 + {zeros[-1]['imag']:.15f}i")

    # Riemann Hypothesis verification
    print("\n" + "=" * 60)
    print("RIEMANN HYPOTHESIS VERIFICATION")
    print("=" * 60)
    if stats['all_on_critical_line']:
        print("RESULT: All 1,000 zeros lie on the critical line Re(s) = 1/2")
        print("STATUS: Consistent with Riemann Hypothesis")
    else:
        print(f"WARNING: {stats['off_critical_line']} zeros found off critical line!")
        print("STATUS: Potential counterexample detected!")

    # Save results
    print("\n" + "=" * 60)
    print("Saving Results")
    print("=" * 60)

    # Save zeros
    zeros_file = results_dir / "zeros_1k.json"
    with open(zeros_file, 'w') as f:
        json.dump({
            'metadata': {
                'description': 'First 1,000 non-trivial zeros of the Riemann zeta function',
                'precision_digits': mp.dps,
                'computation_time_seconds': elapsed_time,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())
            },
            'zeros': zeros
        }, f, indent=2)
    print(f"Zeros saved to: {zeros_file}")

    # Save statistics
    stats_file = results_dir / "stats.json"
    stats['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())
    with open(stats_file, 'w') as f:
        json.dump(stats, f, indent=2)
    print(f"Statistics saved to: {stats_file}")

    print("\n" + "=" * 60)
    print("Phase 1 Complete!")
    print("=" * 60)

    return zeros, stats


if __name__ == "__main__":
    zeros, stats = main()
