# Session 06: 소수 연결 (Prime Number Connection)

## 🎯 목표
리만 영점과 소수 분포의 연결고리를 탐구하고, 명시적 공식(explicit formula)을 검증

---

## 📋 미션

### Phase 1: 명시적 공식 검증
1. 리만-폰 망골트 명시적 공식 구현
2. 소수 계수 함수 π(x)와 영점의 관계 검증
3. 체비쇼프 함수 ψ(x) 분석

### Phase 2: 소수 분포 예측
1. 영점 데이터로 π(x) 예측
2. 실제 π(x)와 비교
3. 오차 분석

### Phase 3: 역방향 분석
1. 소수 분포에서 영점 위치 추론
2. "소수가 영점을 결정하는가, 영점이 소수를 결정하는가?"
3. Euler 곱 공식 분석

---

## 🔧 핵심 코드

### Python - 명시적 공식
```python
import numpy as np
from mpmath import mp, zeta, zetazero, log, pi as mpi

mp.dps = 30

def chebyshev_psi_exact(x):
    """체비쇼프 함수 ψ(x) = Σ log p (p^k ≤ x)"""
    from sympy import primerange, integer_nthroot
    
    result = 0
    for p in primerange(2, int(x) + 1):
        k = 1
        while p**k <= x:
            result += np.log(p)
            k += 1
    return result

def chebyshev_psi_explicit(x, num_zeros=100):
    """
    명시적 공식:
    ψ(x) = x - Σ x^ρ/ρ - log(2π) - ½log(1 - 1/x²)
    
    여기서 Σ는 모든 비자명 영점 ρ에 대한 합
    """
    # 주항
    main_term = x
    
    # 영점 기여 (켤레쌍 포함)
    zero_sum = 0
    for n in range(1, num_zeros + 1):
        rho = zetazero(n)
        # ρ = 0.5 + iγ
        # x^ρ/ρ + x^ρ̄/ρ̄ 계산
        contribution = (x**rho) / rho + (x**rho.conjugate()) / rho.conjugate()
        zero_sum += float(contribution.real)
    
    # 상수항
    constant = float(log(2 * mpi))
    
    # 나머지 항
    if x > 1:
        remainder = 0.5 * float(log(1 - 1/x**2))
    else:
        remainder = 0
    
    return main_term - zero_sum - constant - remainder

# 비교
x_values = [100, 1000, 10000]
for x in x_values:
    exact = chebyshev_psi_exact(x)
    approx = chebyshev_psi_explicit(x, num_zeros=50)
    error = abs(exact - approx)
    print(f"x={x}: 정확={exact:.4f}, 근사={approx:.4f}, 오차={error:.4f}")
```

### Euler 곱 공식
```python
from sympy import primerange
from mpmath import zeta

def euler_product(s, max_prime=1000):
    """
    오일러 곱 공식:
    ζ(s) = Π 1/(1 - p^(-s)) for all primes p
    
    소수와 제타 함수의 직접 연결!
    """
    product = 1.0
    for p in primerange(2, max_prime + 1):
        factor = 1.0 / (1 - p**(-s))
        product *= factor
    return product

# 검증
s = 2
zeta_exact = float(zeta(s))
euler_approx = euler_product(s, max_prime=10000)
print(f"ζ(2) = π²/6 = {zeta_exact:.10f}")
print(f"Euler product: {euler_approx:.10f}")
print(f"오차: {abs(zeta_exact - euler_approx):.2e}")
```

### 소수 계수 함수 연결
```python
from sympy import primepi, prime

def prime_counting_from_zeros(x, num_zeros=100):
    """
    리만 공식:
    π(x) = li(x) - Σ li(x^ρ) + ∫_x^∞ dt/(t(t²-1)log t) - log(2)
    
    여기서 li(x) = ∫_0^x dt/log t
    """
    from mpmath import li
    
    # 주항
    main = float(li(x))
    
    # 영점 기여
    zero_contribution = 0
    for n in range(1, num_zeros + 1):
        rho = zetazero(n)
        # li(x^ρ) + li(x^ρ̄)
        contrib = li(x**rho) + li(x**rho.conjugate())
        zero_contribution += float(contrib.real)
    
    # 상수
    constant = np.log(2)
    
    return main - zero_contribution - constant

# 비교
x_values = [100, 1000, 10000]
for x in x_values:
    exact = primepi(x)
    approx = prime_counting_from_zeros(x, num_zeros=100)
    print(f"π({x}): 정확={exact}, 근사={approx:.1f}, 오차={abs(exact-approx):.1f}")
```

---

## 📊 분석 포인트

### 1. 핵심 연결
```
ζ(s) = Π 1/(1-p^(-s))  [오일러]
      = Σ 1/n^s         [정의]

영점 ↔ 소수 분포
ρ (영점) → π(x) (소수 계수)

RH 참 → π(x)의 최적 오차 범위
       → li(x) - π(x) = O(√x log x)
```

### 2. 왜 RH가 소수에 중요한가?
```
RH 없이: π(x) = li(x) + O(x exp(-c√log x))
RH 있으면: π(x) = li(x) + O(√x log x)

엄청난 차이!
RH → 소수 분포 예측 정확도 대폭 향상
```

### 3. 역방향 질문
```
콜라츠에서 효과적이었던 질문:
"왜 반례가 없는가?"

리만에서:
"소수가 왜 이렇게 분포하는가?"
→ "영점이 왜 임계선에 있어야 하는가?"

소수의 규칙성 = 영점의 규칙성
이 동치가 증명의 열쇠?
```

---

## 📁 출력 파일

```
session-06/
├── PROMPT.md              ← 이 파일
├── explicit_formula.py
├── euler_product.py
├── prime_prediction.py
├── results/
│   ├── psi_comparison.json
│   ├── pi_prediction.json
│   └── euler_verification.json
├── figures/
│   ├── explicit_formula.png
│   ├── prime_vs_zero.png
│   └── error_analysis.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] 명시적 공식 구현 및 검증
2. [ ] π(x) 예측 오차 < 1% (x ≤ 10⁶)
3. [ ] Euler 곱 공식 검증
4. [ ] 소수-영점 연결 문서화

---

## 🔗 연결

- 입력: Session 01 (영점 데이터)
- 출력: Session 12 (종합)
