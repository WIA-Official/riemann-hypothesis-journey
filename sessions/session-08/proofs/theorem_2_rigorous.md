# 정리 2 엄밀화: 영점 밀도 제약

## 2.1 문제 진단

### Phase 4의 한계
```
현재 논증:
가정: σ₀ ≠ 0.5인 영점 존재
→ N(T)에 이상 변동 예상
→ 실제로 N(T)가 이론값과 일치
→ "모순"

문제: "예상되는 변동"의 크기가 정량화되지 않음
N(T)의 오차항 O(log T) 내에 숨을 수 있음
```

---

## 2.2 Riemann-von Mangoldt 공식 정밀 분석

### 정확한 공식

$$N(T) = \frac{T}{2\pi}\log\frac{T}{2\pi} - \frac{T}{2\pi} + \frac{7}{8} + S(T) + O(T^{-1})$$

여기서:
$$S(T) = \frac{1}{\pi}\arg\zeta\left(\frac{1}{2} + iT\right)$$

### S(T)의 알려진 범위

**정리 2.1 (Littlewood, 1924)**:
$$S(T) = O\left(\frac{\log T}{\log\log T}\right)$$

**정리 2.2 (Unconditional)**:
$$S(T) = O(\log T)$$

**RH 가정 시**:
$$S(T) = O\left(\frac{\log T}{\log\log T}\right)$$

---

## 2.3 임계선 밖 영점의 S(T) 기여

### 개별 영점의 기여

영점 $\rho = \sigma + i\gamma$가 $S(T)$에 미치는 기여:
$$\Delta S_\rho(T) = \frac{1}{\pi}\left[\arg(\frac{1}{2} + iT - \rho) - \arg(\frac{1}{2} - \rho)\right]$$

### 임계선 위 영점 (σ = 0.5)

$\rho = \frac{1}{2} + i\gamma$일 때:
$$\Delta S_\rho(T) = \frac{1}{\pi}\arctan\frac{T - \gamma}{\epsilon} \approx \pm\frac{1}{2} \text{ (step function)}$$

### 임계선 밖 영점 (σ ≠ 0.5)

$\rho = \sigma_0 + i\gamma$, $\sigma_0 \neq \frac{1}{2}$일 때:
$$\Delta S_\rho(T) = \frac{1}{\pi}\arctan\frac{T - \gamma}{\frac{1}{2} - \sigma_0}$$

이는 **연속적**으로 변화 (step이 아님)

---

## 2.4 4중 구조의 총 기여 분석

### 4개 영점의 기여 합

$\rho_0 = \sigma_0 + it_0$가 영점이면, 4중 구조:
$$Q = \{\sigma_0 + it_0, \sigma_0 - it_0, (1-\sigma_0) + it_0, (1-\sigma_0) - it_0\}$$

총 기여:
$$\Delta S_Q(T) = \sum_{\rho \in Q} \Delta S_\rho(T)$$

### 정리 2.3 (4중 구조의 상쇄)

**놀라운 결과**: 4중 구조의 총 기여는 대부분 **상쇄**됩니다!

$$\Delta S_Q(T) = \frac{1}{\pi}\left[
\arctan\frac{T - t_0}{\frac{1}{2} - \sigma_0} +
\arctan\frac{T + t_0}{\frac{1}{2} - \sigma_0} +
\arctan\frac{T - t_0}{\sigma_0 - \frac{1}{2}} +
\arctan\frac{T + t_0}{\sigma_0 - \frac{1}{2}}
\right]$$

$\arctan(x) + \arctan(-x) = 0$의 관계로 인해:
$$\Delta S_Q(T) \approx O(1) \text{ (상수 차수)}$$

---

## 2.5 핵심 발견: 상쇄 현상

### 정리 2.4 (함수적 방정식에 의한 상쇄)

4중 구조는 $\sigma = \frac{1}{2}$를 기준으로 대칭이므로,
$S(T)$에 대한 기여가 상당 부분 상쇄됩니다.

**수학적 이유**:
- $\sigma_0$와 $1-\sigma_0$ 영점의 기여가 반대 부호
- $t_0$와 $-t_0$ 영점의 기여도 일부 상쇄

### 함의

> **임계선 밖 영점이 있어도 S(T)에 "눈에 띄는" 이상 없을 수 있음!**

이것이 정리 2의 귀류법적 활용을 **본질적으로 약화**시킴.

---

## 2.6 대안: N(σ, T) 분석

### 정의
$$N(\sigma, T) = \#\{\rho = \sigma' + it : \zeta(\rho) = 0, \sigma' > \sigma, 0 < t \leq T\}$$

### 알려진 결과

**Ingham (1940)**:
$$N(\sigma, T) \ll T^{\frac{3(1-\sigma)}{2-\sigma}} (\log T)^5$$

**Jutila (1977)**:
$$N(\sigma, T) \ll T^{\frac{12(1-\sigma)}{5}} (\log T)^{14}$$

### RH와의 관계

RH가 참이면: $N(\sigma, T) = 0$ for $\sigma > 0.5$
RH가 거짓이면: $N(\sigma, T) > 0$ for some $\sigma > 0.5$

**문제**: 위 정리들은 $N(\sigma, T) = 0$을 증명하지 못함

---

## 2.7 정리 2의 엄밀화 시도

### 접근: 밀도 모순

**가정**: $\sigma_0 > 0.5$인 영점이 무한히 많이 존재

**도출**: Ingham 정리에 의해
$$N(\sigma_0, T) \ll T^{\frac{3(1-\sigma_0)}{2-\sigma_0}}$$

**문제**: 이 상한이 0보다 크므로, 영점 존재와 모순되지 않음

### 결론

$$\boxed{
\text{밀도 정리들은 영점 개수의 상한만 제공}
\text{하한이 0이므로 부재 증명 불가}
}$$

---

## 2.8 부분적 엄밀화: Selberg 등호 분석

### Selberg의 결과

$$\int_0^T |S(t)|^2 dt \sim \frac{1}{2\pi^2} T \log\log T$$

### RH 가정 없이

$$\int_0^T S(t) dt = O(\log T)$$

### 임계선 밖 영점의 영향

4중 구조가 많으면 $\int S^2 dt$가 **증가**해야 함.

그러나 관측된 $\int S^2 dt$는 예측과 일치.

**한계**: 이것도 "관측"에 기반 → 엄밀하지 않음

---

## 2.9 결론

### 정리 2의 엄밀화 상태

| 접근법 | 결과 | 한계 |
|--------|------|------|
| S(T) 분석 | 4중 구조 상쇄 발견 | 상쇄로 인해 탐지 어려움 |
| N(σ,T) 분석 | 상한만 존재 | 하한(=0) 증명 불가 |
| 적분 분석 | 관측과 일치 | 수치적 증거 |

### 핵심 장애물

$$\boxed{
\text{4중 구조의 대칭성으로 인해 S(T)에서 상쇄}
\text{→ 밀도 분석으로 모순 도출 불가}
}$$

### 정리 2 최종 상태

```
완전 엄밀화: ❌ 불가능 (4중 구조 상쇄)
부분 엄밀화: ⚠️ 밀도 상한만 제공
핵심 발견: 함수적 방정식 대칭이 탐지를 방해
```

---

## 2.10 역설적 통찰

> **함수적 방정식이 RH를 "보호"한다**

임계선 밖 영점이 있더라도:
- 쌍대 구조로 인해 S(T)에서 상쇄
- 밀도 분석에서 탐지 어려움
- 개별 효과가 "숨겨짐"

이것은 RH 증명이 어려운 또 다른 본질적 이유.

---

## 참고문헌

1. Selberg, A. (1946). "Contributions to the theory of Riemann zeta-function"
2. Ingham, A.E. (1940). "On the difference between consecutive primes"
3. Jutila, M. (1977). "Zero-density estimates for L-functions"
4. Titchmarsh, E.C. (1986). "The Theory of the Riemann Zeta-Function"
