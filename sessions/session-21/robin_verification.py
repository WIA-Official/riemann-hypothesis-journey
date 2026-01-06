#!/usr/bin/env python3
"""
Robin's Inequality Verification

RH ⟺ σ(n) < e^γ · n · log(log(n))  for all n > 5040

This script verifies Robin's inequality for various numbers and analyzes
the Robin ratio R(n) = σ(n)/(n · log(log(n))).
"""

import math
from typing import List, Tuple, Dict
from functools import lru_cache
import time

# Euler-Mascheroni constant
GAMMA = 0.5772156649015329
E_GAMMA = math.exp(GAMMA)  # ≈ 1.7810724179901593

def sieve_of_eratosthenes(limit: int) -> List[int]:
    """Generate all primes up to limit using Sieve of Eratosthenes."""
    if limit < 2:
        return []

    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False

    for i in range(2, int(limit**0.5) + 1):
        if is_prime[i]:
            for j in range(i*i, limit + 1, i):
                is_prime[j] = False

    return [i for i in range(limit + 1) if is_prime[i]]

def factorize(n: int, primes: List[int]) -> Dict[int, int]:
    """Return prime factorization as {prime: exponent}."""
    factors = {}
    original = n

    for p in primes:
        if p * p > n:
            break
        while n % p == 0:
            factors[p] = factors.get(p, 0) + 1
            n //= p

    if n > 1:
        factors[n] = 1

    return factors

def sigma(n: int, primes: List[int]) -> int:
    """Compute σ(n) = sum of divisors of n."""
    if n == 1:
        return 1

    factors = factorize(n, primes)
    result = 1

    for p, k in factors.items():
        # σ(p^k) = (p^(k+1) - 1)/(p - 1)
        result *= (pow(p, k + 1) - 1) // (p - 1)

    return result

def robin_ratio(n: int, sigma_n: int) -> float:
    """
    Compute Robin ratio R(n) = σ(n)/(n · log(log(n)))

    Robin's inequality: R(n) < e^γ for all n > 5040
    """
    if n <= 2:
        return float('inf')  # log(log(n)) undefined for n ≤ 2

    log_n = math.log(n)
    if log_n <= 1:
        return float('inf')  # log(log(n)) ≤ 0 for n ≤ e

    log_log_n = math.log(log_n)
    if log_log_n <= 0:
        return float('inf')

    return sigma_n / (n * log_log_n)

def verify_robin_range(start: int, end: int, primes: List[int], verbose: bool = True) -> Tuple[bool, int, float]:
    """
    Verify Robin's inequality for n in range [start, end].

    Returns: (all_pass, max_n, max_ratio)
    """
    max_ratio = 0.0
    max_n = start
    violations = []

    for n in range(start, end + 1):
        sigma_n = sigma(n, primes)
        r = robin_ratio(n, sigma_n)

        if r > max_ratio:
            max_ratio = r
            max_n = n

        if n > 5040 and r >= E_GAMMA:
            violations.append((n, r, sigma_n))

    if verbose:
        print(f"Range [{start}, {end}]:")
        print(f"  Max ratio: {max_ratio:.10f} at n = {max_n}")
        print(f"  e^γ = {E_GAMMA:.10f}")
        print(f"  Margin: {E_GAMMA - max_ratio:.10f}")
        if violations:
            print(f"  VIOLATIONS found: {len(violations)}")
            for n, r, s in violations[:5]:
                print(f"    n={n}: R={r:.10f}, σ={s}")
        else:
            print(f"  All pass (n > 5040)")

    return len(violations) == 0, max_n, max_ratio

def generate_primorials(primes: List[int], max_primes: int = 20) -> List[Tuple[int, int]]:
    """
    Generate primorial numbers: N_k = 2 × 3 × 5 × ... × p_k
    Returns list of (k, N_k)
    """
    primorials = []
    n = 1

    for i, p in enumerate(primes[:max_primes]):
        n *= p
        primorials.append((i + 1, n))

    return primorials

def analyze_primorials(primes: List[int], max_primes: int = 15):
    """Analyze Robin ratio for primorial numbers."""
    print("\n=== Primorial Numbers Analysis ===")
    print("N_k = 2 × 3 × 5 × ... × p_k")
    print("-" * 70)
    print(f"{'k':>3} | {'p_k':>5} | {'N_k':>15} | {'σ(N_k)':>15} | {'R(N_k)':>12} | {'Status':>10}")
    print("-" * 70)

    primorials = generate_primorials(primes, max_primes)

    for k, n in primorials:
        sigma_n = sigma(n, primes)
        r = robin_ratio(n, sigma_n)

        if n <= 5040:
            status = "exception"
        elif r < E_GAMMA:
            status = "PASS"
        else:
            status = "VIOLATION!"

        p_k = primes[k - 1]
        print(f"{k:>3} | {p_k:>5} | {n:>15} | {sigma_n:>15} | {r:>12.8f} | {status:>10}")

    print("-" * 70)
    print(f"e^γ = {E_GAMMA:.10f}")

def generate_ca_like_numbers(primes: List[int], limit: int = 10**8) -> List[int]:
    """
    Generate colossally abundant-like numbers.
    These are numbers of form 2^a × 3^b × 5^c × ... with decreasing exponents.
    """
    ca_numbers = [1]

    # Simple generation: multiply by each prime while within limit
    for p in primes:
        new_numbers = []
        for n in ca_numbers:
            mult = n * p
            while mult <= limit:
                new_numbers.append(mult)
                mult *= p
        ca_numbers.extend(new_numbers)

    # Sort and remove duplicates
    ca_numbers = sorted(set(ca_numbers))

    return ca_numbers

def analyze_highly_composite(primes: List[int]):
    """Analyze some known highly composite numbers."""
    print("\n=== Highly Composite Numbers Analysis ===")

    # Known highly composite numbers (numbers with more divisors than any smaller number)
    hc_numbers = [
        1, 2, 4, 6, 12, 24, 36, 48, 60, 120, 180, 240, 360, 720, 840,
        1260, 1680, 2520, 5040, 7560, 10080, 15120, 20160, 25200,
        27720, 45360, 50400, 55440, 83160, 110880, 166320, 221760,
        277200, 332640, 498960, 554400, 665280, 720720
    ]

    print("-" * 80)
    print(f"{'n':>10} | {'σ(n)':>12} | {'R(n)':>12} | {'e^γ - R(n)':>12} | {'Status':>12}")
    print("-" * 80)

    for n in hc_numbers:
        sigma_n = sigma(n, primes)
        r = robin_ratio(n, sigma_n)
        margin = E_GAMMA - r

        if n <= 5040:
            if r > E_GAMMA:
                status = "exception!"
            else:
                status = "≤5040"
        elif r < E_GAMMA:
            status = "PASS"
        else:
            status = "VIOLATION!"

        print(f"{n:>10} | {sigma_n:>12} | {r:>12.8f} | {margin:>12.8f} | {status:>12}")

    print("-" * 80)

def find_exceptions_below_5040(primes: List[int]):
    """Find all n ≤ 5040 where Robin's inequality fails."""
    print("\n=== Exceptions Below 5040 ===")
    print("(Numbers where σ(n) ≥ e^γ × n × log(log(n)))")
    print("-" * 60)

    exceptions = []

    for n in range(3, 5041):  # Start from 3 (log(log(n)) needs n > e^e ≈ 15.15)
        try:
            sigma_n = sigma(n, primes)
            r = robin_ratio(n, sigma_n)

            if r >= E_GAMMA:
                exceptions.append((n, r, sigma_n))
        except:
            pass

    print(f"Found {len(exceptions)} exceptions:\n")

    for n, r, s in exceptions:
        print(f"  n = {n:>5}: R(n) = {r:.8f}, σ(n) = {s}")

    print("\n" + "-" * 60)
    print(f"Largest exception: n = {exceptions[-1][0] if exceptions else 'none'}")
    print(f"This is why Robin's criterion requires n > 5040")

def main():
    print("=" * 70)
    print("Robin's Inequality Verification")
    print("RH ⟺ σ(n) < e^γ × n × log(log(n)) for all n > 5040")
    print("=" * 70)
    print(f"\nConstants:")
    print(f"  γ (Euler-Mascheroni) = {GAMMA:.15f}")
    print(f"  e^γ = {E_GAMMA:.15f}")

    # Generate primes
    print("\nGenerating primes...")
    start_time = time.time()
    PRIME_LIMIT = 10**6
    primes = sieve_of_eratosthenes(PRIME_LIMIT)
    print(f"  Generated {len(primes)} primes up to {PRIME_LIMIT} in {time.time() - start_time:.2f}s")

    # Find exceptions below 5040
    find_exceptions_below_5040(primes)

    # Analyze primorials
    analyze_primorials(primes, max_primes=12)

    # Analyze highly composite numbers
    analyze_highly_composite(primes)

    # Verify in ranges
    print("\n=== Range Verification ===")

    test_ranges = [
        (5041, 10000),
        (10001, 100000),
        (100001, 500000),
        (500001, 1000000),
    ]

    all_pass = True
    overall_max_ratio = 0.0
    overall_max_n = 0

    for start, end in test_ranges:
        print(f"\nChecking range [{start}, {end}]...")
        passed, max_n, max_ratio = verify_robin_range(start, end, primes, verbose=True)
        all_pass = all_pass and passed

        if max_ratio > overall_max_ratio:
            overall_max_ratio = max_ratio
            overall_max_n = max_n

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Overall max R(n) for n > 5040: {overall_max_ratio:.10f} at n = {overall_max_n}")
    print(f"e^γ = {E_GAMMA:.10f}")
    print(f"Margin to boundary: {E_GAMMA - overall_max_ratio:.10f}")

    if all_pass:
        print("\n✓ Robin's inequality verified for all tested n > 5040")
        print("  This provides numerical evidence for RH (not a proof)")
    else:
        print("\n✗ VIOLATIONS FOUND! This would disprove RH!")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
