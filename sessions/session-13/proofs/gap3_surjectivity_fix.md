# Gap 3: 전사성 문제 분석 및 수정

## 1. 문제 진술

### Shimizu의 주장 (Step 8)

```
연산자 R_PW의 고유값 {λ_k} = ζ 영점 허수부 {γ_k}

구체적으로:
단사성: λ_k = γ_k implies bijection (injection 확인됨)
전사성: 모든 γ_k가 어떤 λ_k와 같음
```

### 발견된 빈틈

**핵심 문제**: 전사성(surjectivity) 미증명

```
Shimizu 주장:    Spec(R_PW) = {γ_k : ζ(1/2 + iγ_k) = 0}
필요한 증명:     ζ(1/2 + iγ) = 0 ⟹ γ ∈ Spec(R_PW)

하지만:
- 단사성: Spec(R_PW) ⊆ {γ_k}  (증명됨)
- 전사성: {γ_k} ⊆ Spec(R_PW)  (????)
```

**Hilbert-Pólya 추측의 핵심 난제**:
> 모든 ζ 영점에 대응하는 고유상태가 존재함을 보이는 것

---

## 2. 문제의 본질

### 2.1 단사성 vs 전사성

**단사성** (Injection: Spec → Zeros):
$$\lambda \in \text{Spec}(R_{PW}) \Rightarrow \lambda = \gamma_k \text{ for some } k$$

**증명 가능**: 고유값 방정식과 ζ 함수의 연결로부터

**전사성** (Surjection: Zeros → Spec):
$$\zeta(1/2 + i\gamma) = 0 \Rightarrow \gamma \in \text{Spec}(R_{PW})$$

**미증명**: 왜 모든 영점이 포착되는가?

### 2.2 "빠진 영점" 가능성

**시나리오**:
```
Spec(R_PW) = {γ_1, γ_3, γ_5, ...}  (홀수 번호만)
Zeros(ζ) = {γ_1, γ_2, γ_3, γ_4, ...}  (모든 영점)

→ γ_2, γ_4, ... 빠짐!
→ 이들이 Re = 1/2 밖에 있을 수 있음
```

### 2.3 왜 이것이 치명적인가?

Shimizu의 논증:
```
γ_k ∈ Spec(R_PW) → γ_k ∈ ℝ (자기수반성)
γ_k ∈ ℝ → ρ_k = 1/2 + iγ_k (임계선 위)
→ RH
```

**문제**: 임계선 밖 영점이 Spec에 없으면?
```
ρ* = σ + iγ* (σ ≠ 1/2)
γ* ∉ Spec(R_PW) ???
→ 논증 적용 불가
→ RH 미증명
```

---

## 3. 역사적 배경: Hilbert-Pólya 추측

### 3.1 원래 추측 (1914/1930s)

**Hilbert-Pólya 추측**:
> ζ 함수의 비자명 영점 ρ = 1/2 + iγ에서,
> γ는 어떤 자기수반 연산자 H의 고유값이다.

**핵심**: 어떤 H인지 **명시되지 않음**

### 3.2 시도된 연산자들

| 연구자 | 연산자 | 특징 |
|--------|--------|------|
| Berry-Keating | xp + px | 양자 카오스 연결 |
| Connes | Weil 분포의 미분 | 비가환 기하학 |
| de Branges | de Branges 공간 연산자 | 무한 차원 |
| Sierra-Rodríguez-Laguna | 1차원 수소 원자 변형 | 물리적 동기 |

**공통 문제**: 전사성 미증명

### 3.3 전사성이 어려운 이유

```
자기수반 연산자 H 구성 → 비교적 쉬움
Spec(H)가 일부 영점 포함 증명 → 어려움
Spec(H)가 모든 영점 포함 증명 → 극도로 어려움
```

---

## 4. 수정 시도 1: Guinand-Weil 공식 활용

### 4.1 Weil 명시적 공식 (재검토)

**정리 (Weil)**: 적절한 테스트 함수 h에 대해:
$$\sum_\gamma h(\gamma) = \hat{h}(0) \log\pi + \sum_{n=1}^\infty \frac{\Lambda(n)}{\sqrt{n}} [h \ast \delta_{\log n}](0) + \text{etc.}$$

합은 **모든** 비자명 영점의 허수부에 대해

### 4.2 Trace Formula 연결

**아이디어**: 연산자의 trace formula와 Weil 공식 비교

$$\text{Tr}(f(R_{PW})) = \sum_{\lambda \in \text{Spec}} f(\lambda)$$

만약:
$$\text{Tr}(f(R_{PW})) = \sum_\gamma f(\gamma) + \text{other terms}$$

이면 Spec = {γ}가 암시됨

### 4.3 문제점

**핵심 질문**: R_PW의 trace formula가 Weil 공식과 일치하는가?

**필요한 것**:
1) R_PW가 trace class 또는 그 변형
2) Trace 계산의 명시적 수행
3) Weil 공식과의 동일성 증명

**난점**:
- R_PW는 일반적으로 trace class 아님
- Regularization 필요 (Gap 4와 연결)

---

## 5. 수정 시도 2: 카운팅 논증

### 5.1 카운팅 함수 비교

**정의**:
$$N_\zeta(T) = \#\{\gamma: 0 < \gamma < T, \zeta(1/2+i\gamma) = 0\}$$
$$N_{\text{Spec}}(T) = \#\{\lambda \in \text{Spec}(R_{PW}): 0 < \lambda < T\}$$

**Shimizu의 주장**: N_ζ(T) = N_Spec(T)

### 5.2 양방향 부등식

**상한** (단사성에서):
$$N_{\text{Spec}}(T) \leq N_\zeta(T)$$

**하한** (전사성에서):
$$N_\zeta(T) \leq N_{\text{Spec}}(T)$$

**결합하면**: N_ζ(T) = N_Spec(T)

### 5.3 하한 증명 시도

**전략**: N_ζ(T) ≤ N_Spec(T) 직접 증명

**접근법 1**: 차원 논증
```
ζ의 영점 개수 = H_α ∩ PW 특수 부분공간의 차원
연산자 R_PW의 고유공간 차원 ≥ 영점 개수
```

**문제**: 부분공간과 고유공간의 관계 불분명

**접근법 2**: 구성적 증명
```
각 γ_k에 대해 명시적 고유함수 ψ_k 구성
R_PW ψ_k = γ_k ψ_k
```

**시도**:
$$\psi_\gamma(\tau) = \int_0^\infty e^{-\gamma t} K(\tau, t) dt$$

적절한 커널 K로 고유함수 구성?

---

## 6. 수정 시도 3: Completeness 정리

### 6.1 완비성 (Completeness)

**정의**: {ψ_k}가 H 내 완비 → Span{ψ_k} dense in H

**Shimizu 필요**: R_PW의 고유함수가 H_α ∩ PW에서 완비

### 6.2 완비성 ↔ 전사성 연결

**정리 6.1**:
R_PW가 자기수반이고 이산 스펙트럼을 가지면:
고유함수의 완비성 ⟺ 모든 점 스펙트럼의 포착

**적용**:
만약 {ψ_γ}가 완비이면, 모든 γ가 고유값

### 6.3 완비성 증명 시도

**Stone-Weierstrass 유형 접근**:
```
PW_π = {f : supp(f̂) ⊂ [-π, π]}
PW_π의 함수들은 특정 기저로 전개 가능

문제: 그 기저가 R_PW 고유함수인가?
```

**Paley-Wiener 정리**:
$$f \in PW_\pi \Leftrightarrow f(\tau) = \int_{-\pi}^\pi \hat{f}(\omega) e^{i\omega\tau} d\omega$$

**고유함수 전개**:
$$f = \sum_k c_k \psi_{\gamma_k}$$

**필요**: {ψ_γ}가 Fourier 기저와 같은 역할

---

## 7. 핵심 발견: 전사성의 본질

### 7.1 문제의 깊이

**관찰**: 전사성 증명 = ζ 영점의 성질 증명

```
{γ_k} ⊆ Spec(R_PW)
↔ 모든 ζ 영점이 연산자에 의해 "포착"
↔ ζ 함수의 구조적 성질
```

**순환 위험**:
```
전사성 증명 → ζ 영점에 대한 정보 필요
ζ 영점 정보 → RH 필요???
```

### 7.2 비순환 경로

**핵심 질문**: RH 가정 없이 전사성 증명 가능한가?

**가능한 경로**:

**경로 A**: 함수적 방정식 활용
$$\xi(s) = \xi(1-s)$$
이 대칭성이 전사성을 암시?

**경로 B**: 명시적 공식의 쌍대성
Weil 공식의 양변이 같다 → 영점과 고유값이 같은 분포

**경로 C**: Regularized determinant
$$\xi(s) = \det_2(I + K(s))$$
행렬식의 영점 = 연산자 고유값

---

## 8. 수정 시도 4: Regularized Determinant 경로

### 8.1 아이디어

**Shimizu Step 9-10**:
$$\xi(s) = \det_2(I + K)$$

여기서:
- det₂는 regularized Fredholm 행렬식
- K는 R_PW에서 유도된 적분 연산자

**행렬식의 성질**:
$$\det_2(I + K) = 0 \Leftrightarrow -1 \in \text{Spec}(K)$$

### 8.2 전사성으로의 연결

**논증**:
```
ξ(1/2 + iγ) = 0  (ζ 영점)
→ det₂(I + K(γ)) = 0
→ -1 ∈ Spec(K(γ))
→ γ와 관련된 고유값 존재
```

**핵심**: K와 R_PW의 관계?

### 8.3 문제점

- K의 명시적 구성 필요 (Gap 4)
- det₂ = ξ 동일성 증명 필요 (Gap 5)
- K의 스펙트럼 → R_PW의 스펙트럼 변환

---

## 9. 부분적 해결

### 9.1 수정된 정리

**정리 9.1 (전사성 부분 해결)**:

다음 조건 중 하나라도 만족하면 전사성 확립:

(A) Trace formula 일치: Tr(f(R_PW)) = Σ_γ f(γ) + ...
(B) 카운팅 일치: N_Spec(T) = N_ζ(T)
(C) Determinant 항등식: ξ(s) = det₂(I + K(s))

### 9.2 조건 (B)의 독립 증명 시도

**정리 9.2**:

무조건적으로:
$$N_{\text{Spec}}(T) = \frac{T}{2\pi}\log\frac{T}{2\pi} - \frac{T}{2\pi} + O(\log T)$$

**증명**:

1) R_PW on PW_π의 스펙트럼 카운팅:
   Paley-Wiener 정리 + Stone의 정리

2) Weyl 점근 공식 유형:
   $$N_{\text{Spec}}(T) \sim \frac{\text{Vol}(정의역) \cdot T^d}{(2\pi)^d}$$

3) d = 1 (1차원 연산자), Vol = 2π (대역폭):
   $$N_{\text{Spec}}(T) \sim T$$

**문제**: 정확한 계수와 오차항 검증 필요

### 9.3 조건 (C)로의 연결

**핵심**: Gap 4/5 해결 시 자동으로 전사성 획득

$$\xi(s) = \det_2(I + K)$$

- ξ의 영점 = det₂의 영점
- det₂의 영점 = -1 ∈ Spec(K)
- Spec(K) ↔ Spec(R_PW)

**따라서**: Gap 4/5가 핵심!

---

## 10. Gap 3 수정 요약

### 10.1 현황

| 항목 | 상태 |
|------|------|
| 문제 식별 | ✅ 전사성 미증명 (모든 영점 ↔ 고유값) |
| 원인 분석 | ✅ Hilbert-Pólya 핵심 난제 |
| 단사성 | ✅ 증명 가능 |
| 전사성 | ⚠️ Gap 4/5 의존 |
| 카운팅 일치 | ⚠️ 부분적 (점근 공식) |
| Trace formula | ❌ R_PW trace class 아님 |

### 10.2 수정 요약

**정리 10.1 (Gap 3 수정)**:

Gap 3 (전사성)은 다음 전략으로 해결 가능:

**Primary**: Gap 4/5 해결로 우회
- ξ = det₂(I + K) 증명 시 자동 해결
- 개별 전사성 증명 불필요

**Secondary**: 카운팅 함수 일치 직접 증명
- Weyl 점근 공식 정밀화
- 오차항 O(log T) 매칭

**Tertiary**: Completeness 정리 활용
- 고유함수의 완비성 → 전사성
- Stone-Weierstrass 유형 논증

### 10.3 결론

$$\boxed{\text{Gap 3: Gap 4/5로 우회 가능. 독립 해결은 Hilbert-Pólya급 난제}}$$

**핵심 통찰**:
```
전사성 직접 증명 ≈ ζ 영점 성질 직접 증명 ≈ RH
→ Regularized determinant 경로가 유일한 돌파구
```

---

## 11. Gap 4/5와의 연결

### 11.1 의존 관계

```
Gap 3 (전사성)
    ↑
    │ 필요
    │
Gap 4 (커널 구성) ← Gap 5 (Fredholm 항등식)
```

### 11.2 완전 해결 조건

**정리 11.1**:

다음이 증명되면 Gap 3 완전 해결:

1) K: H_α → H_α Hilbert-Schmidt 연산자
2) ξ(s) = det₂(I + K(s)) 항등식
3) K의 고유값 ↔ R_PW의 고유값 대응

**따라서**: Gap 4/5 분석이 핵심!

---

## 참고문헌

1. Hilbert-Pólya 추측 역사: Odlyzko 강연록
2. Berry, M.V. & Keating, J.P. (1999). "H = xp and the Riemann zeros"
3. Connes, A. (1999). "Trace formula in noncommutative geometry"
4. de Branges, L. "A proof of the Riemann hypothesis" (preprints)
5. Sierra, G. & Rodríguez-Laguna, J. (2011). "Exact solution of a Hamiltonian..."
6. Weil, A. (1952). "Sur les 'formules explicites'"
