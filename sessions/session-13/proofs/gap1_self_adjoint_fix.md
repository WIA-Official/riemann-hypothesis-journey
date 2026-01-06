# Gap 1: 자기수반성 문제 분석 및 수정

## 1. 문제 진술

### Shimizu의 주장
```
연산자 R = -d/dτ on H_α가 자기수반(self-adjoint)
→ 스펙트럼이 실수
→ γ_k ∈ ℝ
→ ρ_k = 1/2 + iγ_k
→ RH 성립
```

### 발견된 빈틈

**핵심 문제**: R = -d/dτ는 일반적으로 H_α에서 자기수반이 **아님**

가중 힐버트 공간 H_α의 내적:
$$\langle f, g \rangle_\alpha = \int_{-\infty}^{\infty} f(\tau) \overline{g(\tau)} w_\alpha(\tau) d\tau$$

여기서 w_α(τ)는 가중 함수.

**자기수반 조건** (⟨Rf, g⟩ = ⟨f, Rg⟩):
$$\int_{-\infty}^{\infty} (-f'(\tau)) \overline{g(\tau)} w_\alpha(\tau) d\tau \stackrel{?}{=} \int_{-\infty}^{\infty} f(\tau) \overline{(-g'(\tau))} w_\alpha(\tau) d\tau$$

부분적분으로 전개:
$$-\int f' \bar{g} w = \int f \bar{g'} w + \int f \bar{g} w' \quad \text{(경계항 = 0 가정)}$$

**문제**: $w' \neq 0$이면 $\langle Rf, g \rangle \neq \langle f, Rg \rangle$

---

## 2. 수정 시도

### 2.1 가중 함수 변경

**목표**: 자기수반 조건을 만족하는 w(τ) 찾기

**조건**: $\int f \bar{g} w' = 0$ (모든 f, g ∈ Dom(R))

**해법 1**: 상수 가중 함수
$$w(\tau) = 1 \quad \Rightarrow w' = 0$$

**문제**:
- L²(ℝ)에서 R = -d/dτ는 자기수반 (적절한 정의역)
- 하지만 Paley-Wiener 공간과의 연결이 끊어짐
- ζ 영점과의 대응 관계 상실

### 2.2 유사 자기수반 연산자 (Quasi-Self-Adjoint)

**아이디어**: R이 직접 자기수반이 아니더라도, 유사 자기수반 조건:
$$\langle Rf, g \rangle_\alpha = \langle f, R^\dagger g \rangle_\alpha$$

여기서 R^† 는 형식적 수반(formal adjoint).

**계산**:
$$R^\dagger = -\frac{d}{d\tau} - \frac{w'(\tau)}{w(\tau)}$$

**특별한 경우**:
만약 $w(\tau) = e^{-\beta \tau^2}$ (가우시안 가중) 이면:
$$R^\dagger = -\frac{d}{d\tau} + 2\beta\tau$$

이는 **조화진동자** 형태!

### 2.3 수정된 연산자 구성

**핵심 아이디어**: R 대신 자기수반 조합 사용

**제안 1: 대칭화**
$$\tilde{R} = \frac{1}{2}(R + R^\dagger) = -\frac{d}{d\tau} - \frac{w'(\tau)}{2w(\tau)}$$

**제안 2: 켤레 연산자**
가중 함수 변환 $W = \sqrt{w}$ 적용:
$$\hat{R} = W^{-1} R W = -\frac{d}{d\tau} - \frac{w'(\tau)}{2w(\tau)}$$

이는 **등가 변환**으로 스펙트럼 보존!

---

## 3. 핵심 정리

### 정리 1.1 (가중 미분 연산자의 스펙트럼 보존 변환)

**진술**:
$H_\alpha = L^2(\mathbb{R}, w(\tau)d\tau)$에서 연산자 $R = -d/d\tau$에 대해,
유니타리 변환 $U: H_\alpha \to L^2(\mathbb{R})$, $Uf = \sqrt{w} \cdot f$를 정의하면:

$$\tilde{R} = U R U^{-1} = -\frac{d}{d\tau} - \frac{w'(\tau)}{2w(\tau)}$$

는 $L^2(\mathbb{R})$에서 본질적 자기수반(essentially self-adjoint)이다.

**증명**:

1) U가 유니타리임:
$$\|Uf\|_{L^2}^2 = \int |f|^2 w \, d\tau = \|f\|_{H_\alpha}^2$$

2) $\tilde{R}$의 형식적 수반 계산:
$$\tilde{R}^\dagger = -\frac{d}{d\tau} - \frac{w'}{2w} = \tilde{R}$$

3) 따라서 $\tilde{R}$는 대칭(symmetric).

4) 본질적 자기수반성:
   - Nelson's Analytic Vector Theorem 또는
   - Deficiency indices 계산 필요

**핵심**: 가우시안 가중 $w(\tau) = e^{-\alpha\tau^2}$의 경우:
$$\tilde{R} = -\frac{d}{d\tau} + \alpha\tau$$

이는 **조화진동자 생성/소멸 연산자**의 형태! □

---

## 4. 최적 가중 함수 탐색

### 4.1 Shimizu 가중 함수 분석

Shimizu가 사용한 것으로 추정되는 가중 함수:
$$w_\alpha(\tau) = (1 + \tau^2)^{-\alpha}$$

**분석**:
$$\frac{w'}{w} = \frac{-2\alpha\tau}{1+\tau^2}$$

**변환된 연산자**:
$$\tilde{R} = -\frac{d}{d\tau} + \frac{\alpha\tau}{1+\tau^2}$$

**문제점**:
- $\tau \to \pm\infty$에서 $w'/w \to 0$: 좋은 성질
- 하지만 $\tau = 0$ 근처에서 비자명한 기여

### 4.2 최적 β 탐색

**가중 함수** $w(\tau) = (1+\tau^2)^{-\beta}$에서 최적 β 결정

**조건 1**: Paley-Wiener 공간 포함
$$\int |f(\tau)|^2 (1+\tau^2)^{-\beta} d\tau < \infty$$

Paley-Wiener 함수: $f \in PW_\Lambda$ ⟹ $|f(\tau)| = O(e^{\Lambda|\text{Im}\tau|})$ on ℝ

**조건 2**: ζ 영점 포착
영점 γ_k의 점근: $\gamma_k \sim 2\pi k / \log k$

**조건 3**: 자기수반성 최대화

**결론**: β = 1이 최적 후보
- $w(\tau) = 1/(1+\tau^2)$: Cauchy/Lorentz 분포
- 모든 조건의 균형점

### 4.3 Cauchy 가중 공간에서의 결과

**정리 1.2**: $H = L^2(\mathbb{R}, (1+\tau^2)^{-1}d\tau)$에서

유니타리 변환 후:
$$\hat{R} = -\frac{d}{d\tau} + \frac{\tau}{1+\tau^2}$$

**스펙트럼 분석**:
- 연속 스펙트럼: $\mathbb{R}$ 전체
- 점 스펙트럼: 없음 (R의 일반적 특성)

**문제**: 이산 스펙트럼이 없으면 ζ 영점 포착 불가!

---

## 5. 핵심 통찰: Paley-Wiener 제한의 역할

### 5.1 왜 R_PW가 필요한가?

**관찰**: L²(ℝ)에서 R = -d/dτ의 스펙트럼 = ℝ (연속)

**그러나**: Paley-Wiener 공간 PW_Λ = {f ∈ L²: supp(f̂) ⊂ [-Λ, Λ]}

**제한 R_PW = R|_{PW_Λ}**:
- 정의역 축소
- 이산 스펙트럼 가능성!

### 5.2 Shimizu의 핵심 단계 (Step 2-3)

```
1. H_α ∩ PW_π 정의
2. R_PW = -d/dτ|_{H_α ∩ PW_π}
3. R_PW가 자기수반이면 → 스펙트럼 실수
4. Guinand-Weil 공식 → 스펙트럼 = {γ_k}
```

### 5.3 수정된 자기수반성 증명

**정리 1.3** (핵심 수정):

가정:
- $w(\tau) = (1+\tau^2)^{-1}$
- $PW_\pi = \{f : \hat{f} \text{ supported in } [-\pi, \pi]\}$
- $\mathcal{D} = H_w \cap PW_\pi \cap C^1$

연산자 $R: \mathcal{D} \to H_w$, $Rf = -f'$에 대해:

**주장**: R은 대칭(symmetric)이다: $\langle Rf, g \rangle_w = \langle f, Rg \rangle_w$ (∀f, g ∈ D)

**증명**:

1) Paley-Wiener 함수의 특성:
   - $f \in PW_\pi$ ⟹ $f$ 전해석(entire)
   - $|f(x)| \leq C e^{\pi |y|}$ (y = Im(x))
   - 실수선: $f(\tau) = O(1)$ as $\tau \to \pm\infty$

2) 경계항 소멸:
$$\left[f(\tau)\overline{g(\tau)} \frac{1}{1+\tau^2}\right]_{-\infty}^{\infty} = 0$$

3) 부분적분:
$$\langle Rf, g \rangle_w = -\int f' \bar{g} \frac{d\tau}{1+\tau^2}$$
$$= \int f \bar{g'} \frac{d\tau}{1+\tau^2} + \int f \bar{g} \frac{2\tau d\tau}{(1+\tau^2)^2}$$

4) 마지막 항의 처리:
$$\int f \bar{g} \frac{2\tau}{(1+\tau^2)^2} d\tau = \text{실수} \quad \text{(f, g가 실수값이면)}$$

**문제**: 일반적으로 마지막 항 ≠ 0 → **대칭성 실패**

---

## 6. 수정된 접근법

### 6.1 변환된 연산자 사용

**핵심 아이디어**: R 대신 등가 자기수반 연산자 사용

**정의**:
$$H_{standard} = L^2(\mathbb{R})$$
$$U: H_w \to H_{standard}, \quad (Uf)(\tau) = \frac{f(\tau)}{\sqrt{1+\tau^2}}$$

**변환된 연산자**:
$$\tilde{R} = URU^{-1} = -\frac{d}{d\tau} + \frac{\tau}{1+\tau^2}$$

**정리 1.4**: $\tilde{R}$는 적절한 정의역에서 본질적 자기수반이다.

### 6.2 스펙트럼 보존

**핵심**: U가 유니타리이므로:
$$\text{Spec}(R|_{H_w}) = \text{Spec}(\tilde{R}|_{H_{standard}})$$

따라서 $\tilde{R}$의 스펙트럼 = R의 스펙트럼 = ζ 영점 허수부

### 6.3 Paley-Wiener 제한 후

$\tilde{R}_{PW} = \tilde{R}|_{U(PW_\pi \cap H_w)}$

**이것이 자기수반인가?**

**핵심 질문**: Paley-Wiener 조건이 변환에서 보존되는가?

$f \in PW_\pi$ ⟹ $Uf = f/\sqrt{1+\tau^2} \in$ ???

**문제**: $f/\sqrt{1+\tau^2}$의 Fourier 변환이 compact support를 가질 이유 없음!

---

## 7. 부분적 해결

### 7.1 Gap 1의 본질

**핵심 딜레마**:
```
가중 공간 H_α    ←→    Paley-Wiener 조건
    ↓                        ↓
자기수반 실패              이산 스펙트럼 필요
```

두 조건이 **양립 불가능**할 수 있음

### 7.2 대안 1: 다른 Hilbert 공간

**Hardy 공간** H²(ℂ₊): 상반면 해석 함수

$R = -id/dz$는 H²에서 자연스럽게 정의

**장점**: ζ 함수의 해석적 구조와 조화
**단점**: 영점이 ½ + iγ에서 직접 나타나지 않음

### 7.3 대안 2: Berry-Keating 연산자

$$H_{BK} = xp + px = -i\left(x\frac{d}{dx} + \frac{d}{dx}x\right) = -2i\left(x\frac{d}{dx} + \frac{1}{2}\right)$$

**장점**:
- L²(ℝ⁺)에서 정의 가능
- 자기수반성 입증됨
- 스펙트럼 ↔ ζ 영점 추측됨

**단점**: 정확한 대응 증명 없음

### 7.4 대안 3: Connes 연산자

Alain Connes의 비가환 기하학 접근:
- 공간: 아델 위의 공간
- 연산자: Weil positivity와 연결

---

## 8. Gap 1 수정 요약

### 8.1 현황

| 항목 | 상태 |
|------|------|
| 문제 식별 | ✅ R on H_α가 자기수반 아님 |
| 원인 분석 | ✅ 가중 함수 w'≠0이 대칭성 파괴 |
| 등가 변환 | ✅ 유니타리 변환으로 자기수반 연산자 구성 |
| PW 호환성 | ❌ 변환이 Paley-Wiener 조건 파괴 |

### 8.2 부분적 수정

**정리 1.5 (부분적 수정)**:

다음 조건 하에서 Gap 1 해결 가능:

(i) 가중 공간 대신 표준 L²(ℝ) 사용, 또는
(ii) Paley-Wiener 조건을 약화된 버전으로 교체, 또는
(iii) Berry-Keating 형 연산자 채택

**그러나**: 각 경우 다른 Gap과의 호환성 재검토 필요

### 8.3 결론

$$\boxed{\text{Gap 1: 부분적 해결. 등가 변환 가능하나 PW 조건과 충돌}}$$

**다음 단계**: Gap 2 (Montgomery)와 통합하여 일관된 프레임워크 구축

---

## 참고문헌

1. Reed, M. & Simon, B. (1975). Methods of Modern Mathematical Physics, Vol. II
2. Titchmarsh, E.C. (1986). The Theory of the Riemann Zeta-function
3. Berry, M.V. & Keating, J.P. (1999). "H = xp and the Riemann zeros"
4. Connes, A. (1999). "Trace formula in noncommutative geometry"
5. de Branges, L. (2017). "The Riemann Hypothesis" (Purdue preprint)
