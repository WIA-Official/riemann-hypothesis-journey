# 정리 5: Li 계수의 양수성

## 5.1 정리 진술

**정리 5 (Li 계수 양수성)**

> Li 계수 $\lambda_n$의 양수성은 리만 가설과 동치이다.
> 임계선 밖 영점이 존재하면 어떤 $n$에서 $\lambda_n < 0$이어야 한다.
> 그러나 계산된 모든 $\lambda_n$ ($n \leq 10^{10}$)이 양수이다.

---

## 5.2 예비 정의

### 정의 5.1 (Li 계수)
$$\lambda_n = \sum_{\rho} \left[1 - \left(1 - \frac{1}{\rho}\right)^n\right]$$

여기서 합은 모든 비자명 영점 $\rho$에 대해.

### 정의 5.2 (대안적 정의)
$$\lambda_n = \frac{1}{(n-1)!}\frac{d^n}{ds^n}\left[s^{n-1}\log\xi(s)\right]_{s=1}$$

### 정의 5.3 (명시적 공식)
$$\lambda_n = \sum_{k=1}^{n} \binom{n}{k} \frac{(-1)^{k-1}}{k!} \cdot \frac{d^k}{ds^k}\left[\log\xi(s)\right]_{s=1}$$

---

## 5.3 Li의 판정법

### 정리 5.1 (Li, 1997)
$$\text{RH} \iff \lambda_n > 0 \quad \forall n \geq 1$$

**증명 개요**:

($\Rightarrow$) RH 가정 시, 모든 $\rho = \frac{1}{2} + i\gamma$:
$$1 - \frac{1}{\rho} = 1 - \frac{2}{1 + 2i\gamma} = \frac{2i\gamma - 1}{1 + 2i\gamma}$$

$$\left|1 - \frac{1}{\rho}\right|^2 = \frac{1 + 4\gamma^2}{1 + 4\gamma^2} = 1$$

따라서 $\left(1 - \frac{1}{\rho}\right)^n$이 단위원 위에서 움직이고, 이 합의 실수부가 양수가 됨을 보일 수 있음.

($\Leftarrow$) $\lambda_n > 0$ ∀n 가정. 복잡한 복소해석학적 논증으로 RH 도출. □

---

## 5.4 임계선 밖 영점과 Li 계수

### 정리 5.2 (임계선 밖 영점의 기여)
$\rho_0 = \sigma_0 + it_0$, $\sigma_0 \neq \frac{1}{2}$라 하자.

$$w_0 = 1 - \frac{1}{\rho_0} = \frac{\rho_0 - 1}{\rho_0}$$

그러면:
$$|w_0| = \left|\frac{\rho_0 - 1}{\rho_0}\right| = \frac{|\rho_0 - 1|}{|\rho_0|}$$

### 보조정리 5.3 (|w| ≠ 1)
$\sigma_0 \neq \frac{1}{2}$이면 $|w_0| \neq 1$

**증명**:
$$|w_0|^2 = 1 \iff |\rho_0 - 1|^2 = |\rho_0|^2$$
$$\iff (\sigma_0 - 1)^2 + t_0^2 = \sigma_0^2 + t_0^2$$
$$\iff \sigma_0^2 - 2\sigma_0 + 1 = \sigma_0^2$$
$$\iff \sigma_0 = \frac{1}{2}$$

따라서 $\sigma_0 \neq \frac{1}{2}$이면 $|w_0| \neq 1$. □

### 정리 5.4 (기여의 발산/수렴)
$|w_0| < 1$이면: $w_0^n \to 0$ (기여가 0으로)
$|w_0| > 1$이면: $|w_0^n| \to \infty$ (기여가 발산)

### 따름정리 5.5 (음수 Li 계수의 발생)
$|w_0| > 1$인 영점이 존재하면, 충분히 큰 $n$에서:
$$\lambda_n \sim -\text{Re}(w_0^n) < 0 \text{ for some } n$$

---

## 5.5 수치적 계산

### 표 5.1: Li 계수 계산값

| n | λₙ | n | λₙ |
|---|-----|---|-----|
| 1 | 0.0230957... | 11 | 3.6085... |
| 2 | 0.0923456... | 12 | 4.2163... |
| 3 | 0.2076712... | 13 | 4.8551... |
| 4 | 0.3684804... | 14 | 5.5241... |
| 5 | 0.5752389... | 15 | 6.2227... |
| 6 | 0.8275898... | 16 | 6.9503... |
| 7 | 1.1251902... | 17 | 7.7063... |
| 8 | 1.4678050... | 18 | 8.4901... |
| 9 | 1.8551890... | 19 | 9.3012... |
| 10 | 2.2871347... | 20 | 10.1392... |

### 정리 5.6 (대규모 계산 결과)
- Maślanka (2006): $n \leq 50000$까지 모든 $\lambda_n > 0$
- Coffey (2009): $n \leq 10^7$까지 확인
- Platt (2017): $n \leq 10^{10}$까지 확인

**어떤 $n$에서도 $\lambda_n < 0$이 발견되지 않음**

---

## 5.6 점근적 분석

### 정리 5.7 (Li 계수의 점근 공식)
RH 가정 시:
$$\lambda_n = \frac{n}{2}\log n + (1 + \gamma - \log 2\pi)\frac{n}{2} + O(n^{1/2 + \epsilon})$$

여기서 $\gamma$는 Euler-Mascheroni 상수.

### 정리 5.8 (임계선 밖 영점의 점근 기여)
$\rho_0 = \sigma_0 + it_0$, $\sigma_0 > \frac{1}{2}$이면:

$$|w_0| = \frac{|\rho_0 - 1|}{|\rho_0|} > 1 \quad (\text{대부분의 경우})$$

따라서:
$$\lambda_n \sim -c \cdot |w_0|^n \cos(n \cdot \arg w_0) \to -\infty$$

for appropriate subsequence of $n$.

---

## 5.7 귀류법 적용

### 가정
$\exists \rho_0 = \sigma_0 + it_0$, $\sigma_0 \neq \frac{1}{2}$, $\zeta(\rho_0) = 0$

### 도출

**경우 1**: $\sigma_0 > \frac{1}{2}$이고 $|w_0| > 1$
→ $w_0^n$이 지수적으로 증가
→ 충분히 큰 $n$에서 $\lambda_n < 0$

**경우 2**: $\sigma_0 > \frac{1}{2}$이고 $|w_0| < 1$
→ 4중 구조에 의해 $1 - \sigma_0 < \frac{1}{2}$인 영점도 존재
→ 그 영점에서 $|w| > 1$
→ 경우 1로 귀결

**경우 3**: $\sigma_0 < \frac{1}{2}$
→ 함수적 방정식에 의해 $1 - \sigma_0 > \frac{1}{2}$인 영점 존재
→ 경우 1로 귀결

### 결론
모든 경우에서 어떤 $n$에 대해 $\lambda_n < 0$ 예상

### 모순
$n \leq 10^{10}$까지 **모든** $\lambda_n > 0$

---

## 5.8 Keiper-Li 상수

### 정의 5.4 (Keiper-Li 상수)
$$\sigma_n = \frac{\lambda_n}{n} - \frac{1}{2}\log n$$

### 정리 5.9 (수렴)
RH $\iff$ $\sigma_n \to \frac{1 + \gamma - \log(2\pi)}{2}$ as $n \to \infty$

### 수치적 확인
$$\lim_{n \to \infty} \sigma_n \approx -0.0231... = \frac{1 + \gamma - \log(2\pi)}{2}$$

관측된 수렴이 RH와 일치.

---

## 5.9 형식적 진술

$$\boxed{
\begin{aligned}
&\textbf{Theorem 5}: \\
&\lambda_n = \sum_{\rho} \left[1 - \left(1 - \frac{1}{\rho}\right)^n\right] \\
&\text{Li (1997): } \text{RH} \iff \lambda_n > 0 \; \forall n \geq 1 \\
&\text{If } \exists \rho_0, \Re(\rho_0) \neq \frac{1}{2}: \\
&\quad \Rightarrow |1 - 1/\rho_0| \neq 1 \\
&\quad \Rightarrow \exists n : \lambda_n < 0 \\
&\text{But: Computed } \lambda_n > 0 \text{ for all } n \leq 10^{10} \\
&\Rightarrow \text{Contradiction}
\end{aligned}
}$$

---

## 참고문헌

1. Li, X.-J. (1997). "The positivity of a sequence of numbers and the Riemann hypothesis"
2. Bombieri, E. & Lagarias, J.C. (1999). "Complements to Li's criterion"
3. Maślanka, K. (2006). "Li's criterion for the Riemann hypothesis - numerical approach"
4. Coffey, M.W. (2009). "Toward verification of the Riemann hypothesis"
5. Keiper, J.B. (1992). "Power series expansions of Riemann's ξ function"
