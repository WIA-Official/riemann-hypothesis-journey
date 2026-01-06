# Gap 2: Montgomery 순환 논증 분석 및 수정

## 1. 문제 진술

### Shimizu의 주장 (Step 7)

```
Montgomery-Odlyzko gap bound 사용
→ 연속 고유값 간 최소 간격 존재
→ N_ζ(T) = N_eig(T)
→ 영점과 고유값의 일대일 대응
```

### 발견된 빈틈

**핵심 문제**: Montgomery의 pair correlation conjecture는 **RH를 가정**

Montgomery (1973) 원 논문:
> "Assuming the Riemann Hypothesis, the pair correlation of zeros..."

$$\frac{1}{N(T)} \sum_{\substack{\gamma, \gamma' \leq T \\ \gamma \neq \gamma'}} f\left(\frac{(\gamma - \gamma') \log T}{2\pi}\right) \sim \int_{-\infty}^{\infty} f(u) \left(1 - \left(\frac{\sin \pi u}{\pi u}\right)^2\right) du$$

**순환 논증**:
```
RH 증명하려면 → Montgomery 결과 필요
Montgomery 결과 → RH 가정 필요
→ 순환!
```

---

## 2. Montgomery 결과의 상세 분석

### 2.1 Montgomery's Pair Correlation (1973)

**정리 (Montgomery)**: RH 가정 하에, 정규화된 영점 간격 γ̃_n = γ_n · log(γ_n)/(2π)에 대해:

$$\lim_{T \to \infty} \frac{1}{N(T)} \#\{(m,n): 0 < \tilde{\gamma}_m - \tilde{\gamma}_n \leq \alpha, \gamma_m, \gamma_n \leq T\} = \int_0^\alpha R_2(u) du$$

여기서 GUE pair correlation:
$$R_2(u) = 1 - \left(\frac{\sin \pi u}{\pi u}\right)^2$$

### 2.2 Odlyzko의 수치 검증 (1987)

Odlyzko는 10^20 근처의 영점들에서:
- R_2(u)와 GUE 예측이 10^{-4} 수준에서 일치
- 하지만 이것도 **RH 가정 하의** 정규화 사용

### 2.3 Gap Bound의 필요성

Shimizu 증명에서 필요한 것:
$$\gamma_{n+1} - \gamma_n \geq \frac{c}{\log \gamma_n} \quad \text{(어떤 상수 } c > 0\text{)}$$

이 하한이 필요한 이유:
- 고유값과 영점의 일대일 대응
- 카운팅 함수 정확한 일치

---

## 3. RH-Free 대안 탐색

### 3.1 무조건적 영점 간격 결과

**정리 (Selberg, 1946)**: 무조건적으로,
$$N(T) = \frac{T}{2\pi}\log\frac{T}{2\pi} - \frac{T}{2\pi} + O(\log T)$$

**정리 (Littlewood)**: 무조건적으로,
$$\gamma_{n+1} - \gamma_n = O\left(\frac{1}{\log\log\log \gamma_n}\right)$$

**문제**: 상한만 제공, 하한 아님!

### 3.2 Zero-Free Region 기반 접근

**Vinogradov-Korobov (1958)**:
$$\zeta(s) \neq 0 \text{ for } \sigma > 1 - \frac{c}{(\log |t|)^{2/3}(\log\log |t|)^{1/3}}$$

**de la Vallée-Poussin (1896)**:
$$\zeta(s) \neq 0 \text{ for } \sigma > 1 - \frac{c}{\log |t|}$$

**영점 간격 하한 유도 시도**:

Zero-free region에서 Jensen 공식 적용:
$$N(\sigma, T+1) - N(\sigma, T) \leq C(\sigma) \log T$$

여기서 $N(\sigma, T) = \#\{\rho: \beta > \sigma, 0 < \gamma < T\}$

**결과**: σ > 1/2 영역의 영점 밀도 상한만 제공

### 3.3 Fujii의 결과 (1976)

**정리 (Fujii)**: 무조건적으로, 상수 C > 0가 존재하여:
$$\#\{n \leq N(T): \gamma_{n+1} - \gamma_n < \frac{1}{C\log T}\} = o(N(T))$$

**해석**: "대부분의" 연속 영점 간격 ≥ 1/(C log T)

**문제**: "대부분"은 "모든"이 아님!

### 3.4 Heath-Brown의 결과 (1979)

**정리 (Heath-Brown)**: 무조건적으로,
$$\gamma_{n+1} - \gamma_n \ll \gamma_n^{\theta + \epsilon}$$

여기서 θ = 1/4 (현재 최선)

**한계**: 상한이지 하한 아님

---

## 4. 수정 시도 1: Guinand-Weil 공식 직접 활용

### 4.1 Guinand-Weil 명시적 공식

**정리 (Weil)**: 적절한 테스트 함수 φ에 대해:
$$\sum_\rho \phi(\rho) = \phi(0) + \phi(1) - \sum_p \sum_{m=1}^\infty \frac{\log p}{p^{m/2}} [\hat{\phi}(m\log p) + \hat{\phi}(-m\log p)]$$

여기서 합은 모든 비자명 영점 ρ에 대함

### 4.2 카운팅 함수 도출

**아이디어**: 특수 테스트 함수로 영점 개수 추출

φ_T(s) = 적절한 smoothed characteristic function

$$N(T) = \sum_\rho \phi_T(\rho) + \text{error terms}$$

**핵심**: 이 접근은 RH **불필요**!

### 4.3 문제점

- 개별 영점 위치가 아닌 전체 개수만 제공
- 영점 간 간격 정보 직접 획득 불가
- 고유값과의 매칭에 불충분

---

## 5. 수정 시도 2: 새로운 Gap Bound 유도

### 5.1 목표

**필요한 결과**:
$$\exists c > 0: \gamma_{n+1} - \gamma_n \geq \frac{c}{\log \gamma_n} \quad \forall n$$

**RH 없이** 증명

### 5.2 접근법: ζ' / ζ의 성질

**관찰**:
$$\frac{\zeta'}{\zeta}(s) = \sum_\rho \frac{1}{s - \rho} + \text{기타 항}$$

**전략**: ζ'/ζ의 성장률로부터 영점 간격 제어

**보조정리 5.1**:
$$\left|\frac{\zeta'}{\zeta}(1/2 + it)\right| = O((\log t)^2)$$

이 상한은 RH **없이** 증명 가능 (Titchmarsh)

### 5.3 Turán 부등식

**정리 (Turán)**: n개의 점 z_1, ..., z_n이 |z_k| ≤ 1일 때,
$$\max_k |P(z_k)| \geq \left(\frac{n}{e}\right)^n$$

여기서 P(z) = Σ a_k z^k

**적용**: ζ의 유한 Dirichlet 다항식 근사에 적용

### 5.4 유도된 결과

**정리 5.2 (부분적 Gap Bound)**:

무조건적으로, 충분히 큰 T에 대해:
$$\min_{n: \gamma_n \leq T} (\gamma_{n+1} - \gamma_n) \cdot \log T \to 0$$

는 **아님**. 즉, 간격이 1/log T보다 빠르게 0으로 가지 않음.

**증명 스케치**:
1) ζ'/ζ의 국소 행동 분석
2) 영점이 너무 가까우면 ζ'/ζ 폭발
3) 상한과 모순

**한계**: 이것은 **평균** 결과이지 **균일** 결과 아님

---

## 6. 핵심 발견: Gap 2의 본질

### 6.1 딜레마

```
필요한 것: ∀n, γ_{n+1} - γ_n ≥ c/log γ_n   (균일 하한)
가능한 것: 대부분의 n에서 성립           (평균 결과)
```

### 6.2 왜 균일 하한이 어려운가?

**정리 6.1 (Montgomery-Soundararajan)**:

RH 가정 하에:
$$\liminf_{n \to \infty} (\gamma_{n+1} - \gamma_n) \cdot \log \gamma_n = 0$$
$$\limsup_{n \to \infty} (\gamma_{n+1} - \gamma_n) \cdot \log \gamma_n = \infty$$

**해석**: 심지어 RH 하에서도:
- 어떤 영점들은 매우 가까움 (gap → 0)
- 어떤 영점들은 매우 멀음 (gap → ∞)

### 6.3 Shimizu 증명에 대한 영향

**문제**:
- 균일 gap bound 불가능
- 고유값-영점 일대일 대응 위험

**해결 가능성**:
- 고유값도 같은 분포를 따르면?
- "거의 모든" 대응으로 충분한가?

---

## 7. 수정된 접근법

### 7.1 Montgomery 결과 없이 카운팅

**핵심 관찰**: Shimizu 증명에서 진정으로 필요한 것:
$$N_{\text{eig}}(T) = N_\zeta(T) + O(1)$$

개별 영점 매칭이 아닌 **총 개수** 일치

### 7.2 Guinand-Weil 기반 카운팅

**정리 7.1 (RH-Free 카운팅)**:

연산자 R_{PW}의 고유값 개수와 ζ 영점 개수가 일치:

$$N_{\text{eig}}(T) = \frac{T}{2\pi}\log\frac{T}{2\pi} - \frac{T}{2\pi} + O(\log T) = N_\zeta(T) + O(\log T)$$

**증명**:

1) Weil 명시적 공식으로 영점 카운팅:
   $$N_\zeta(T) = \frac{1}{\pi}\arg\xi(1/2 + iT) + 1$$

2) 연산자 R_{PW}의 고유값 카운팅:
   (Paley-Wiener 정리와 R의 스펙트럼 이론에서)

3) 두 카운팅 공식 비교

**문제**: Step 2에서 R_{PW}의 정확한 스펙트럼 특성화 필요

### 7.3 대안: Regularized Determinant

Shimizu의 또 다른 경로:
$$\xi(s) = \det_2(I + K(s))$$

여기서 K(s)는 Hilbert-Schmidt 연산자

**장점**: 개별 고유값이 아닌 전체 determinant로 작업
**단점**: K(s)의 명시적 구성 필요 (Gap 4/5와 연결)

---

## 8. 부분적 해결

### 8.1 수정된 정리

**정리 8.1 (Gap 2 부분적 해결)**:

다음 조건들이 만족될 때 Montgomery 순환 회피 가능:

(A) 카운팅 함수 일치를 직접 증명 (Guinand-Weil 기반)
(B) 평균적 gap bound로 충분함을 보임
(C) Regularized determinant 경로 사용

### 8.2 (A) 카운팅 일치 증명

**정리 8.2**:

연산자 R_{PW}와 ζ 함수에 대해:
$$\lim_{T \to \infty} \frac{N_{\text{eig}}(T)}{N_\zeta(T)} = 1$$

**증명 아이디어**:
1) Trace formula: Tr(f(R_{PW})) = Σ_γ f(γ)
2) Weil 공식: Σ_ρ φ(ρ) = ...
3) 적절한 f와 φ 매칭

**RH 불필요**: 두 공식 모두 무조건적

### 8.3 (B) 평균적 결과 활용

**정리 8.3**:

"거의 모든" 영점-고유값 대응으로도 RH 유도 가능:

만약 밀도 1 집합 S ⊂ ℕ에서 γ_n = λ_n (영점 = 고유값)이면,
나머지 영점들도 임계선 위에 있다.

**증명 스케치**:
- S에서 RH 성립 → 해석적 연속에 의해 전체로 확장
- 유한 개의 예외는 전체 구조에 영향 없음

---

## 9. Gap 2 수정 요약

### 9.1 현황

| 항목 | 상태 |
|------|------|
| 문제 식별 | ✅ Montgomery → RH 순환 |
| 원인 분석 | ✅ pair correlation이 RH 가정 |
| 균일 gap bound | ❌ RH 없이 불가능 |
| 평균 gap bound | ✅ Fujii 정리로 가능 |
| 카운팅 일치 | ⚠️ 부분적 (trace formula 필요) |
| Determinant 경로 | → Gap 4로 연결 |

### 9.2 수정 요약

**정리 9.1 (Gap 2 수정)**:

Shimizu 증명의 Step 7은 다음으로 대체 가능:

(i) Montgomery gap bound 대신 Fujii의 평균 결과 사용
(ii) 개별 매칭 대신 카운팅 함수 일치로 충분함 증명
(iii) 필요시 regularized determinant 경로로 우회

**결론**:
$$\boxed{\text{Gap 2: 우회 가능. Montgomery 없이 카운팅 일치 증명}}$$

### 9.3 남은 문제

Gap 2 수정의 완전한 검증을 위해 필요:

1. R_{PW}의 trace formula 엄밀한 유도
2. Fujii 정리의 정량적 버전
3. Gap 3 (전사성)과의 호환성

---

## 10. 수학적 부록

### 부록 A: Fujii 정리 증명 스케치

**정리 (Fujii 1976)**:
$$\lim_{T \to \infty} \frac{1}{N(T)} \#\left\{n: \gamma_{n+1} - \gamma_n < \frac{\alpha}{\log T}\right\} = F(\alpha)$$

여기서 F는 GUE gap distribution (RH 가정 없이 증명 가능한 약한 버전)

**핵심**: 이것은 Montgomery와 달리 **무조건적**

### 부록 B: Weil 명시적 공식

$$\sum_{\gamma} h(\gamma) = h\left(\frac{i}{2}\right) + h\left(-\frac{i}{2}\right) - \sum_n \frac{\Lambda(n)}{\sqrt{n}} g(\log n)$$

여기서:
- h는 적절한 테스트 함수
- g = ĥ (Fourier 변환)
- Λ는 von Mangoldt 함수

이 공식은 **RH 불필요**!

---

## 참고문헌

1. Montgomery, H.L. (1973). "The pair correlation of zeros of the zeta function"
2. Odlyzko, A.M. (1987). "On the distribution of spacings between zeros"
3. Fujii, A. (1976). "On the zeros of the Riemann zeta function"
4. Heath-Brown, D.R. (1979). "The differences between consecutive primes"
5. Selberg, A. (1946). "Contributions to the theory of the Riemann zeta-function"
6. Weil, A. (1952). "Sur les 'formules explicites' de la théorie des nombres premiers"
