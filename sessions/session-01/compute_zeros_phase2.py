#!/usr/bin/env python3
"""
Riemann Zeta Function Zero Computation - Phase 2
Session 01: Extended computation (10K, 100K zeros) and precision comparison

This script extends Phase 1 to compute larger batches of zeros
and compare different precision levels.
"""

import json
import time
import sys
from pathlib import Path
from mpmath import mp, zetazero, zeta


def compute_zero_batch(start: int, end: int, precision: int = 50, verbose: bool = True) -> tuple:
    """
    Compute a batch of zeros with specified precision.

    Returns:
        Tuple of (zeros_list, stats_dict)
    """
    mp.dps = precision

    zeros = []
    on_critical_line = 0
    verified = 0
    max_deviation = 0
    max_zeta_mag = 0

    total = end - start + 1
    start_time = time.time()

    for i, n in enumerate(range(start, end + 1), 1):
        zero = zetazero(n)

        # Calculate metrics
        deviation = abs(zero.real - mp.mpf('0.5'))
        zeta_mag = float(abs(zeta(zero)))

        if deviation < mp.mpf('1e-30'):
            on_critical_line += 1
        if zeta_mag < 1e-30:
            verified += 1

        if float(deviation) > max_deviation:
            max_deviation = float(deviation)
        if zeta_mag > max_zeta_mag:
            max_zeta_mag = zeta_mag

        zeros.append({
            'n': n,
            'real': float(zero.real),
            'imag': float(zero.imag),
            'on_critical_line': deviation < mp.mpf('1e-30'),
            'verified': zeta_mag < 1e-30
        })

        if verbose and (i % 1000 == 0 or i == total):
            elapsed = time.time() - start_time
            rate = i / elapsed if elapsed > 0 else 0
            eta = (total - i) / rate if rate > 0 else 0
            print(f"  [{precision}dp] Progress: {i}/{total} ({i/total*100:.1f}%) - "
                  f"Rate: {rate:.1f}/s - ETA: {eta:.0f}s")

    elapsed = time.time() - start_time

    stats = {
        'total_zeros': total,
        'on_critical_line': on_critical_line,
        'off_critical_line': total - on_critical_line,
        'verified': verified,
        'max_deviation': max_deviation,
        'max_zeta_magnitude': max_zeta_mag,
        'computation_time': elapsed,
        'precision_digits': precision,
        'first_zero_imag': zeros[0]['imag'],
        'last_zero_imag': zeros[-1]['imag']
    }

    return zeros, stats


def compute_10k():
    """Compute first 10,000 zeros."""
    print("=" * 60)
    print("Phase 2.1: Computing 10,000 zeros")
    print("=" * 60)

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(exist_ok=True)

    zeros, stats = compute_zero_batch(1, 10000, precision=50)

    # Save results
    with open(results_dir / "zeros_10k.json", 'w') as f:
        json.dump({
            'metadata': {
                'description': 'First 10,000 non-trivial zeros',
                'precision_digits': 50,
                'computation_time_seconds': stats['computation_time'],
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())
            },
            'zeros': zeros
        }, f, indent=2)

    print(f"\nResults:")
    print(f"  Total: {stats['total_zeros']}")
    print(f"  On critical line: {stats['on_critical_line']} ({stats['on_critical_line']/stats['total_zeros']*100:.2f}%)")
    print(f"  Off critical line: {stats['off_critical_line']}")
    print(f"  Time: {stats['computation_time']:.1f}s ({stats['computation_time']/60:.1f}min)")
    print(f"  Rate: {stats['total_zeros']/stats['computation_time']:.2f} zeros/sec")

    return stats


def compute_100k():
    """Compute first 100,000 zeros."""
    print("=" * 60)
    print("Phase 2.2: Computing 100,000 zeros")
    print("=" * 60)
    print("NOTE: This will take approximately 2+ hours")
    print()

    results_dir = Path(__file__).parent / "results"

    zeros, stats = compute_zero_batch(1, 100000, precision=50)

    # Save results (only essential fields to reduce file size)
    with open(results_dir / "zeros_100k.json", 'w') as f:
        json.dump({
            'metadata': {
                'description': 'First 100,000 non-trivial zeros',
                'precision_digits': 50,
                'computation_time_seconds': stats['computation_time'],
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())
            },
            'zeros': zeros
        }, f)

    print(f"\nResults:")
    print(f"  Total: {stats['total_zeros']}")
    print(f"  On critical line: {stats['on_critical_line']} ({stats['on_critical_line']/stats['total_zeros']*100:.2f}%)")
    print(f"  Off critical line: {stats['off_critical_line']}")
    print(f"  Time: {stats['computation_time']:.1f}s ({stats['computation_time']/3600:.2f}hr)")

    return stats


def precision_comparison():
    """Compare computation at different precision levels."""
    print("=" * 60)
    print("Phase 2.3: Precision Comparison")
    print("=" * 60)

    results_dir = Path(__file__).parent / "results"
    precisions = [15, 25, 50]
    test_range = (1, 100)  # Test with first 100 zeros

    comparison_results = {}

    for prec in precisions:
        print(f"\nTesting {prec}-digit precision...")
        zeros, stats = compute_zero_batch(test_range[0], test_range[1], precision=prec, verbose=False)

        comparison_results[f'{prec}_digits'] = {
            'precision': prec,
            'zeros_computed': stats['total_zeros'],
            'on_critical_line': stats['on_critical_line'],
            'max_deviation': stats['max_deviation'],
            'max_zeta_magnitude': stats['max_zeta_mag'] if 'max_zeta_mag' in stats else stats['max_zeta_magnitude'],
            'computation_time': stats['computation_time'],
            'rate': stats['total_zeros'] / stats['computation_time']
        }

        print(f"  Time: {stats['computation_time']:.2f}s")
        print(f"  Rate: {stats['total_zeros']/stats['computation_time']:.1f} zeros/sec")
        print(f"  Max |zeta(s)|: {stats['max_zeta_magnitude']:.2e}")

    # Also test with first 1000 zeros for timing comparison
    print("\n" + "-" * 40)
    print("Timing comparison (1000 zeros):")
    print("-" * 40)

    timing_results = {}
    for prec in precisions:
        print(f"\n{prec}-digit precision:")
        mp.dps = prec
        start = time.time()

        for n in range(1, 1001):
            zetazero(n)
            if n % 200 == 0:
                elapsed = time.time() - start
                print(f"  {n}/1000 - {elapsed:.1f}s")

        elapsed = time.time() - start
        timing_results[prec] = {
            'time_seconds': elapsed,
            'rate': 1000 / elapsed
        }
        print(f"  Total: {elapsed:.1f}s ({1000/elapsed:.1f} zeros/sec)")

    # Save comparison
    with open(results_dir / "precision_comparison.json", 'w') as f:
        json.dump({
            'test_100_zeros': comparison_results,
            'timing_1000_zeros': timing_results,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())
        }, f, indent=2)

    print("\n" + "=" * 60)
    print("Precision Comparison Summary")
    print("=" * 60)
    print(f"\n{'Precision':<12} {'Time (1k)':<12} {'Rate':<15} {'Speedup vs 50dp'}")
    print("-" * 55)
    base_time = timing_results[50]['time_seconds']
    for prec in precisions:
        t = timing_results[prec]['time_seconds']
        r = timing_results[prec]['rate']
        speedup = base_time / t
        print(f"{prec} digits    {t:>8.1f}s    {r:>8.1f}/sec    {speedup:>8.2f}x")

    return comparison_results, timing_results


def main():
    """Main execution for Phase 2."""
    print("\n" + "=" * 60)
    print("RIEMANN ZETA ZERO COMPUTATION - PHASE 2")
    print("=" * 60)
    print()

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(exist_ok=True)

    all_stats = {}

    # Phase 2.1: 10,000 zeros
    print("\n")
    stats_10k = compute_10k()
    all_stats['phase_2_1_10k'] = stats_10k

    # Phase 2.3: Precision comparison (do this before 100k since it's faster)
    print("\n")
    comparison, timing = precision_comparison()
    all_stats['phase_2_3_precision'] = {
        'comparison': comparison,
        'timing': timing
    }

    # Phase 2.2: 100,000 zeros (longest computation)
    print("\n")
    proceed = input("Proceed with 100,000 zeros? This will take ~2+ hours. (y/n): ")
    if proceed.lower() == 'y':
        stats_100k = compute_100k()
        all_stats['phase_2_2_100k'] = stats_100k

    # Save combined stats
    with open(results_dir / "phase2_stats.json", 'w') as f:
        json.dump(all_stats, f, indent=2)

    # Final summary
    print("\n" + "=" * 60)
    print("PHASE 2 COMPLETE")
    print("=" * 60)

    print("\nRiemann Hypothesis Status:")
    for phase, stats in all_stats.items():
        if 'off_critical_line' in stats:
            off = stats['off_critical_line']
            total = stats['total_zeros']
            status = "CONSISTENT" if off == 0 else "VIOLATION DETECTED"
            print(f"  {phase}: {total} zeros - {status}")

    print("\nAll results saved to:", results_dir)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "10k":
            compute_10k()
        elif sys.argv[1] == "100k":
            compute_100k()
        elif sys.argv[1] == "precision":
            precision_comparison()
        else:
            print("Usage: python compute_zeros_phase2.py [10k|100k|precision]")
    else:
        main()
