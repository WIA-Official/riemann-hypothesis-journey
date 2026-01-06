# Session 11: Weil's Criterion (Weil 기준)

## 🎯 목표
Weil의 명시적 공식과 양성 기준을 이해하고 검증하여 RH와의 동치성 확인

---

## 📋 미션

### Phase 1: Weil 명시적 공식
1. 공식 구현
2. 테스트 함수로 검증
3. 소수와 영점의 균형

### Phase 2: 양성 기준
1. 양성 조건 공식화
2. 수치적 검증
3. 위반 사례 탐색

### Phase 3: RH 연결
1. 양성 ⟺ RH 증명 검토
2. 다른 동치 기준과 비교
3. 종합

---

## 🔧 핵심 코드

### Python - Weil 명시적 공식
```python
from mpmath import mp, zeta, zetazero, log, gamma, pi as mpi
import numpy as np
from sympy import primerange

mp.dps = 30

def weil_explicit_formula(f, f_hat, max_prime=1000, num_zeros=100):
    """
    Weil 명시적 공식:
    
    Σ_p Σ_m (log p) × f(m log p) / p^(m/2)
    = f̂(i/2) + f̂(-i/2) - Σ_ρ f̂((ρ - 1/2)/i)
    
    여기서:
    - p: 소수
    - ρ: 비자명 영점
    - f: 테스트 함수
    - f̂: f의 푸리에 변환
    """
    # 왼쪽: 소수 합
    prime_sum = 0
    for p in primerange(2, max_prime + 1):
        log_p = float(log(p))
        m = 1
        while p**m <= max_prime**2:
            arg = m * log_p
            prime_sum += log_p * f(arg) / (p**(m/2))
            m += 1
    
    # 오른쪽: 영점 합
    zero_sum = 0
    for n in range(1, num_zeros + 1):
        rho = zetazero(n)
        # (ρ - 1/2) / i = γ (허수부)
        gamma_n = float(rho.imag)
        zero_sum += f_hat(gamma_n)  # 실수 인자
        zero_sum += f_hat(-gamma_n)  # 켤레
    
    # 상수항
    constant = f_hat(0.5j) + f_hat(-0.5j)  # 근사
    
    return {
        'prime_sum': prime_sum,
        'zero_sum': zero_sum,
        'constant': constant,
        'difference': abs(prime_sum - (float(constant) - zero_sum))
    }

# 테스트 함수: 가우시안
def gaussian(x, sigma=1):
    return np.exp(-x**2 / (2 * sigma**2))

def gaussian_hat(t, sigma=1):
    return sigma * np.sqrt(2 * np.pi) * np.exp(-sigma**2 * t**2 / 2)

result = weil_explicit_formula(gaussian, gaussian_hat)
print(f"소수 합: {result['prime_sum']:.6f}")
print(f"영점 합: {result['zero_sum']:.6f}")
print(f"차이: {result['difference']:.6f}")
```

### Weil 양성 기준
```python
def weil_positivity_criterion():
    """
    Weil의 양성 기준:
    
    RH ⟺ 모든 적절한 테스트 함수 g에 대해
         Σ_ρ g((ρ - 1/2)/i) g̅((ρ - 1/2)/i) ≥ 0
    
    즉, 영점에서의 양 2차 형식
    """
    explanation = {
        'statement': '영점에서의 2차 형식이 양정치',
        'condition': 'Σ_ρ |g(γ)|² ≥ 0 (항상 참)',
        'real_condition': '영점이 임계선 위 ⟹ γ 실수 ⟹ 양성',
        'RH_connection': '임계선 밖 영점 ⟹ γ에 허수부 ⟹ 양성 위반 가능'
    }
    return explanation

for k, v in weil_positivity_criterion().items():
    print(f"{k}: {v}")
```

### 수치적 양성 검증
```python
def check_positivity(test_func, num_zeros=100):
    """
    Σ |f(γₙ)|² 계산
    
    이 값이 음수가 되면 RH 위반
    (하지만 실제로는 항상 양수일 것)
    """
    total = 0
    
    for n in range(1, num_zeros + 1):
        rho = zetazero(n)
        gamma_n = float(rho.imag)
        
        val = test_func(gamma_n)
        total += abs(val)**2
    
    return {
        'sum': total,
        'positive': total > 0,
        'num_zeros': num_zeros
    }

# 다양한 테스트 함수로 검증
test_functions = {
    'gaussian': lambda t: np.exp(-t**2),
    'sinc': lambda t: np.sinc(t) if t != 0 else 1,
    'exponential': lambda t: np.exp(-abs(t))
}

for name, func in test_functions.items():
    result = check_positivity(func, num_zeros=200)
    print(f"{name}: 합 = {result['sum']:.6f}, 양성 = {result['positive']}")
```

### Bombieri-Lagarias 일반화
```python
def bombieri_lagarias_criterion():
    """
    Bombieri-Lagarias (1999):
    
    Li's criterion의 일반화
    임의의 점 집합 R = {ρ}에 대해 유사한 조건 성립
    
    RH ⟺ 특정 양성 조건
    """
    generalization = {
        'original_li': 'λₙ > 0 for all n',
        'generalized': '임의의 합리적 점 집합에 대해 유사',
        'connection': 'Weil 양성과 Li 양성이 연결됨',
        'implication': '여러 동치 기준이 같은 구조'
    }
    return generalization

print("\nBombieri-Lagarias 일반화:")
for k, v in bombieri_lagarias_criterion().items():
    print(f"  {k}: {v}")
```

---

## 📊 분석 포인트

### 1. Weil 명시적 공식의 의미
```
소수 합 = 영점 합 + 상수

이것이 의미하는 것:
- 소수 분포 정보 = 영점 위치 정보
- 한쪽을 알면 다른 쪽도 알 수 있음
- 푸리에 이중성

RH:
- 영점이 모두 임계선 위
- 소수 분포가 "최적으로 균일"
- 둘이 동치
```

### 2. 양성 조건의 기하학
```
영점 = 점 집합 R
테스트 함수 = R 위의 함수

양성:
Σ_ρ |f(ρ)|² ≥ 0

항상 참인 것 같지만...
ρ가 실수가 아니면 복잡해짐

RH 참 ⟹ γ 모두 실수 ⟹ 단순한 양성
RH 거짓 ⟹ 복소 γ 존재 ⟹ 위상 간섭 가능
```

### 3. 콜라츠 연결
```
콜라츠: 
명시적 공식 = 합류 규칙
(n, n+1) 쌍 → 3단계 합류

리만-Weil:
명시적 공식 = 소수-영점 균형
모든 소수 → 모든 영점

비슷한 "이중성" 구조
```

---

## 📁 출력 파일

```
session-11/
├── PROMPT.md              ← 이 파일
├── weil_formula.py
├── positivity_check.py
├── bombieri_lagarias.py
├── results/
│   ├── explicit_formula_test.json
│   ├── positivity_results.json
│   └── criterion_summary.json
├── figures/
│   ├── prime_zero_balance.png
│   ├── positivity_verification.png
│   └── test_functions.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] Weil 명시적 공식 구현
2. [ ] 양성 조건 검증
3. [ ] 다양한 테스트 함수로 확인
4. [ ] RH 연결 문서화

---

## 🔗 연결

- 입력: Session 01 (영점), Session 06 (소수)
- 출력: Session 12 (종합)
