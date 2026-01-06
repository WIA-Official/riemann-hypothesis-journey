/*!
Session 18: Rust 독립 검증 - 점근 분석
==========================================
목표: Session 17 Python 분석을 Rust로 완전 독립 재검증
- Session 16 lambda 데이터 로드
- 독립적인 점근 분석 수행
- C (오차 상한) 및 N₀ (교차점) 계산
- Python 결과와 비교
*/

use clap::Parser;
use rug::Float;
use serde::{Deserialize, Serialize};
use std::fs;

/// 고정밀도 연산을 위한 정밀도 (512-bit)
const PRECISION: u32 = 512;

#[derive(Parser, Debug)]
#[command(author, version, about = "Session 18: Independent Rust asymptotic verification")]
struct Args {
    /// Path to Session 16 lambda summary JSON
    #[arg(short, long, default_value = "../../session-16/results/lambda_summary.json")]
    input: String,

    /// Output directory
    #[arg(short, long, default_value = "../results")]
    output: String,
}

/// Lambda 데이터 구조 (Session 16에서 로드)
#[derive(Deserialize, Debug)]
struct LambdaData {
    n: usize,
    lambda: f64,
    #[allow(dead_code)]
    asymptotic_pred: f64,
    #[allow(dead_code)]
    margin: Option<f64>,
}

/// 점근 분석 결과
#[derive(Serialize, Debug)]
struct AsymptoticAnalysis {
    // Session 정보
    session: String,
    timestamp: String,

    // 데이터 정보
    num_data_points: usize,
    n_range: (usize, usize),

    // 점근 상수
    asymptotic_c: f64,
    gamma: f64,

    // 오차 분석
    error_constant_C: f64,
    error_constant_C_raw: f64, // 안전 마진 전
    max_error_ratio_n: usize,

    // N₀ 분석
    n0_crossover: usize,
    n0_theoretical: f64, // 4C²
    margin_at_n0: f64,
    lambda_at_n0: f64,

    // 마진 통계
    first_margin_gt_1_n: Option<usize>,
    margin_stats: MarginStats,

    // Python 비교
    python_comparison: PythonComparison,
}

#[derive(Serialize, Debug)]
struct MarginStats {
    min: f64,
    max: f64,
    median: f64,
    checkpoints: Vec<MarginCheckpoint>,
}

#[derive(Serialize, Debug)]
struct MarginCheckpoint {
    n: usize,
    lambda: f64,
    asymptotic: f64,
    error: f64,
    margin: f64,
    status: String, // "✓" or "○"
}

#[derive(Serialize, Debug)]
struct PythonComparison {
    python_c: f64,
    python_n0: usize,
    rust_c: f64,
    rust_n0: usize,
    c_diff_percent: f64,
    n0_diff_percent: f64,
    agreement: String,
}

/// 점근 공식: λₙ ≈ (n/2)ln(n) + cn + (1/4)ln(n)
/// c = (1 + γ - ln(4π))/2 ≈ -0.4769
fn asymptotic_formula(n: usize, c: f64) -> f64 {
    if n == 0 {
        return 0.0;
    }
    let n_f = n as f64;
    let ln_n = n_f.ln();
    (n_f / 2.0) * ln_n + c * n_f + 0.25 * ln_n
}

/// 점근 상수 c 계산
fn compute_asymptotic_c() -> (f64, f64) {
    let gamma_val = Float::with_val(PRECISION, 0.5772156649015329); // Euler-Mascheroni
    let pi_val = Float::with_val(PRECISION, rug::float::Constant::Pi);
    let four_pi = Float::with_val(PRECISION, &pi_val * 4.0);
    let ln_4pi = four_pi.ln();

    let one = Float::with_val(PRECISION, 1.0);
    let two = Float::with_val(PRECISION, 2.0);

    // c = (1 + γ - ln(4π))/2
    let temp1 = Float::with_val(PRECISION, &one + &gamma_val);
    let numerator = Float::with_val(PRECISION, temp1 - &ln_4pi);
    let c = Float::with_val(PRECISION, numerator / &two);

    (c.to_f64(), gamma_val.to_f64())
}

/// 오차 상한 C 계산
/// |λₙ - asymptotic(n)| ≤ C·√n·ln(n)
fn compute_error_constant(data: &[LambdaData], c: f64) -> (f64, usize, f64) {
    let mut max_ratio = 0.0_f64;
    let mut max_ratio_n = 0;

    for item in data.iter() {
        if item.n > 10 {
            // 너무 작은 n은 제외
            let asymptotic = asymptotic_formula(item.n, c);
            let error = (item.lambda - asymptotic).abs();

            let n_f = item.n as f64;
            let sqrt_n = n_f.sqrt();
            let ln_n = n_f.ln();

            // error / (√n · ln(n))
            let ratio = error / (sqrt_n * ln_n);

            if ratio > max_ratio {
                max_ratio = ratio;
                max_ratio_n = item.n;
            }
        }
    }

    (max_ratio, max_ratio_n, max_ratio)
}

/// 안전 계수 계산: safety_factor(n) = [주항] / [오차 상한]
///                                  = (n/2·ln(n)) / (C·√n·ln(n))
///                                  = √n / (2C)
/// safety_factor > 1이면 주항이 오차를 지배 → λₙ > 0 보장
fn compute_safety_factor(n: usize, c_const: f64) -> f64 {
    if n <= 1 || c_const <= 0.0 {
        return f64::INFINITY;
    }
    let n_f = n as f64;
    n_f.sqrt() / (2.0 * c_const)
}

/// 레거시 마진 계산 (비교용)
fn compute_margin_legacy(lambda: f64, n: usize, c_const: f64) -> f64 {
    if n <= 1 {
        return f64::INFINITY;
    }
    let n_f = n as f64;
    let error_bound = c_const * n_f.sqrt() * n_f.ln();
    if error_bound > 0.0 {
        lambda / error_bound
    } else {
        f64::INFINITY
    }
}

/// N₀ 찾기: safety_factor(n) > 1이 되는 최소 n
/// 이론값: n > 4C² → N₀ = 4C²
fn find_n0(data: &[LambdaData], c_const: f64) -> Option<(usize, f64, f64)> {
    // 작은 n은 건너뛰고 의미 있는 범위에서 찾기
    for item in data.iter().filter(|d| d.n > 100) {
        let safety = compute_safety_factor(item.n, c_const);
        if safety > 1.0 {
            return Some((item.n, safety, item.lambda));
        }
    }
    None
}

/// 안전 계수 통계 계산
fn compute_margin_stats(data: &[LambdaData], c_const: f64) -> MarginStats {
    let mut safety_factors: Vec<f64> = data
        .iter()
        .filter(|d| d.n > 10)
        .map(|d| compute_safety_factor(d.n, c_const))
        .filter(|m| m.is_finite())
        .collect();

    safety_factors.sort_by(|a, b| a.partial_cmp(b).unwrap());

    let min = *safety_factors.first().unwrap_or(&0.0);
    let max = *safety_factors.last().unwrap_or(&0.0);
    let median = if safety_factors.is_empty() {
        0.0
    } else {
        safety_factors[safety_factors.len() / 2]
    };

    // 주요 체크포인트
    let checkpoints_n = vec![1000, 5000, 10000, 20000, 30000, 40000, 50000, 60000, 70000, 80000, 90000, 100000];
    let c_asymptotic = compute_asymptotic_c().0;

    let checkpoints: Vec<MarginCheckpoint> = checkpoints_n
        .iter()
        .filter_map(|&cp_n| {
            data.iter().find(|d| d.n == cp_n).map(|d| {
                let asymptotic = asymptotic_formula(d.n, c_asymptotic);
                let error = (d.lambda - asymptotic).abs();
                let safety = compute_safety_factor(d.n, c_const);
                MarginCheckpoint {
                    n: d.n,
                    lambda: d.lambda,
                    asymptotic,
                    error,
                    margin: safety,
                    status: if safety > 1.0 { "✓".to_string() } else { "○".to_string() },
                }
            })
        })
        .collect();

    MarginStats {
        min,
        max,
        median,
        checkpoints,
    }
}

fn main() {
    let args = Args::parse();

    println!("{}", "═".repeat(72));
    println!("  Session 18: Rust 독립 검증 - 점근 분석");
    println!("  Session 17 Python 결과 독립 재검증");
    println!("{}", "═".repeat(72));
    println!();

    // Phase 1: Load data
    println!("━━━ Phase 1: 데이터 로드 ━━━");
    let json_content = fs::read_to_string(&args.input)
        .unwrap_or_else(|e| panic!("Failed to read {}: {}", args.input, e));

    let data: Vec<LambdaData> = serde_json::from_str(&json_content)
        .unwrap_or_else(|e| panic!("Failed to parse JSON: {}", e));

    println!("  파일: {}", args.input);
    println!("  데이터 포인트: {} 개", data.len());
    println!(
        "  범위: n ∈ [{}, {}]",
        data.first().map(|d| d.n).unwrap_or(0),
        data.last().map(|d| d.n).unwrap_or(0)
    );
    println!();

    // Phase 2: Compute asymptotic constant
    println!("━━━ Phase 2: 점근 상수 계산 ━━━");
    let (c, gamma) = compute_asymptotic_c();
    println!("  γ (Euler-Mascheroni) = {:.16}", gamma);
    println!("  c = (1 + γ - ln(4π))/2 = {:.16}", c);
    println!();

    // Phase 3: Error analysis
    println!("━━━ Phase 3: 오차 분석 ━━━");
    let (c_raw, max_n, _) = compute_error_constant(&data, c);
    let c_const = c_raw; // No safety margin - pure calculation

    println!("  최대 오차 비율 발생: n = {}", max_n);
    println!("  C (raw) = {:.10}", c_raw);
    println!("  C (사용) = {:.10}", c_const);
    println!();

    // Phase 4: N₀ determination
    println!("━━━ Phase 4: N₀ 결정 ━━━");
    let n0_theoretical = 4.0 * c_const * c_const;
    println!("  이론값: N₀ = 4C² = {:.2}", n0_theoretical);

    let (n0, margin_at_n0, lambda_at_n0) = find_n0(&data, c_const)
        .unwrap_or_else(|| {
            println!("  ⚠ 경고: margin > 1인 지점을 찾지 못했습니다");
            (0, 0.0, 0.0)
        });

    if n0 > 0 {
        println!("  실제값: N₀ = {} (margin = {:.6})", n0, margin_at_n0);
        println!("  λ(N₀) = {:.10}", lambda_at_n0);
    }
    println!();

    // Phase 5: Margin statistics
    println!("━━━ Phase 5: 마진 분석 ━━━");
    let margin_stats = compute_margin_stats(&data, c_const);

    println!("  마진 통계:");
    println!("    최솟값: {:.6}", margin_stats.min);
    println!("    중앙값: {:.6}", margin_stats.median);
    println!("    최댓값: {:.6}", margin_stats.max);
    println!();

    println!("  주요 체크포인트:");
    for cp in margin_stats.checkpoints.iter() {
        println!(
            "    n = {:>6}: λ = {:>10.4}, 점근 = {:>10.4}, 오차 = {:>8.4}, 마진 = {:>8.4} {}",
            cp.n, cp.lambda, cp.asymptotic, cp.error, cp.margin, cp.status
        );
    }
    println!();

    // Phase 6: Python comparison
    println!("━━━ Phase 6: Python 결과 비교 ━━━");
    let python_c = 120.0; // Session 17 result
    let python_n0 = 57600; // Session 17 result

    let c_diff = ((c_const - python_c) / python_c * 100.0).abs();
    let n0_diff = ((n0 as f64 - python_n0 as f64) / python_n0 as f64 * 100.0).abs();

    let agreement = if c_diff < 10.0 && n0_diff < 10.0 {
        "EXCELLENT (< 10% difference)".to_string()
    } else if c_diff < 20.0 && n0_diff < 20.0 {
        "GOOD (< 20% difference)".to_string()
    } else {
        "DIVERGENT (> 20% difference)".to_string()
    };

    let comparison = PythonComparison {
        python_c,
        python_n0,
        rust_c: c_const,
        rust_n0: n0,
        c_diff_percent: c_diff,
        n0_diff_percent: n0_diff,
        agreement: agreement.clone(),
    };

    println!("  오차 상한 C:");
    println!("    Python (Session 17): {:.4}", python_c);
    println!("    Rust   (Session 18): {:.4}", c_const);
    println!("    차이: {:.2}%", c_diff);
    println!();

    println!("  교차점 N₀:");
    println!("    Python (Session 17): {}", python_n0);
    println!("    Rust   (Session 18): {}", n0);
    println!("    차이: {:.2}%", n0_diff);
    println!();

    println!("  일치 여부: {}", agreement);
    println!();

    // Generate report
    let report = AsymptoticAnalysis {
        session: "18".to_string(),
        timestamp: chrono::Utc::now().to_rfc3339(),
        num_data_points: data.len(),
        n_range: (
            data.first().map(|d| d.n).unwrap_or(0),
            data.last().map(|d| d.n).unwrap_or(0),
        ),
        asymptotic_c: c,
        gamma,
        error_constant_C: c_const,
        error_constant_C_raw: c_raw,
        max_error_ratio_n: max_n,
        n0_crossover: n0,
        n0_theoretical,
        margin_at_n0,
        lambda_at_n0,
        first_margin_gt_1_n: if n0 > 0 { Some(n0) } else { None },
        margin_stats,
        python_comparison: comparison,
    };

    // Save report
    fs::create_dir_all(&args.output).ok();
    let report_path = format!("{}/rust_verification.json", args.output);
    let report_json = serde_json::to_string_pretty(&report)
        .expect("Failed to serialize report");

    fs::write(&report_path, report_json)
        .unwrap_or_else(|e| panic!("Failed to write report: {}", e));

    println!("━━━ 완료 ━━━");
    println!("  보고서 저장: {}", report_path);
    println!();

    println!("{}", "═".repeat(72));
    println!("  Session 18: Rust 독립 검증 완료");
    println!();
    println!("  핵심 결과:");
    println!("    C  = {:.4} (Python: {:.4})", c_const, python_c);
    println!("    N₀ = {} (Python: {})", n0, python_n0);
    println!("    일치도: {}", agreement);
    println!("{}", "═".repeat(72));
}
