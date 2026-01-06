# Li 계수 대규모 계산 (Rust)

## 목표

100,000개의 Li 계수를 고성능으로 계산하여 Li's Criterion을 광범위하게 검증합니다.

## 특징

- **고정밀 연산**: `rug` crate (GMP 기반)
- **병렬 처리**: `rayon` crate로 멀티코어 활용
- **영점 캐싱**: 영점을 미리 계산하여 재사용
- **진행 상황**: 실시간 진행률 및 ETA 표시

## 빌드 및 실행

### 요구 사항

- Rust 1.70 이상
- GMP 라이브러리

```bash
# Ubuntu/Debian
sudo apt-get install libgmp-dev

# macOS
brew install gmp
```

### 빌드

```bash
cd rust
cargo build --release
```

### 실행

```bash
cargo run --release
```

릴리스 모드로 실행하면 최적화가 적용되어 훨씬 빠릅니다.

## 출력

결과는 `../results/li_100k.json`에 저장됩니다:

```json
{
  "metadata": {
    "session": "09",
    "phase": "4",
    "num_coefficients": 100000,
    "num_zeros_used": 1000,
    "precision_bits": 150,
    "computation_time_sec": 1234.56
  },
  "coefficients": [
    {"n": 1, "lambda_n": 0.0219469200, "positive": true},
    ...
  ],
  "analysis": {
    "all_positive": true,
    "min_lambda": 0.0219469200,
    "max_lambda": 123456.789,
    "min_n": 1,
    "max_n": 100000
  }
}
```

## 성능

예상 성능 (4-core CPU):
- **영점 캐싱**: ~10초
- **100,000개 계산**: ~20-30분
- **총 실행 시간**: ~30-40분

병렬화로 단일 스레드 대비 3-4배 빠릅니다.

## 주의사항

### 영점 근사

현재 구현은 Gram points를 사용한 영점 근사를 사용합니다:

```
ρ_k ≈ 1/2 + i·t_k
t_k ≈ 2π·k / log(k/(2πe))
```

더 정확한 계산을 위해서는:
1. mpmath Python 바인딩 사용
2. 외부 영점 데이터베이스 로드
3. Riemann-Siegel formula 구현

### 메모리

100,000개 계수 저장 시 약 10MB 메모리 사용.

## 확장

더 많은 계수 계산:

```rust
let max_n = 1_000_000;  // 100만개
let num_zeros = 5000;    // 5000개 영점
```

주의: 계산 시간이 선형적으로 증가합니다.

## 검증

Python 구현과 비교하여 정확도 검증:

```bash
# Python (첫 100개)
python li_coefficient.py

# Rust (첫 100개는 포함됨)
cargo run --release

# 비교
python compare_results.py
```
