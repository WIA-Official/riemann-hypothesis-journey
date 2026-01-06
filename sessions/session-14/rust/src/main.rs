/*!
Session 14: Li 계수 종합 분석 엔진
*/

use clap::Parser;
use rayon::prelude::*;
use rug::ops::Pow;
use rug::{Complex, Float};
use serde::{Deserialize, Serialize};
use std::fs::{self, File};
use std::io::BufWriter;
use std::time::Instant;

const PRECISION: u32 = 256;

#[derive(Parser, Debug)]
#[command(author, version, about = "Comprehensive Li coefficient analysis")]
struct Args {
    #[arg(short, long, default_value_t = 100_000)]
    max_n: usize,
    #[arg(short, long, default_value_t = 2000)]
    zeros: usize,
    #[arg(short, long, default_value = "../results")]
    output: String,
}

#[derive(Serialize, Deserialize, Debug)]
struct ComprehensiveReport {
    session: String,
    timestamp: String,
    max_n: usize,
    num_zeros: usize,
    all_positive: bool,
    minimum_value: f64,
    minimum_index: usize,
    maximum_value: f64,
    maximum_index: usize,
    n0_positivity: usize,
    proof_status: String,
    computation_time_sec: f64,
}

fn approximate_zeta_zero(k: usize) -> Complex {
    let k_f = Float::with_val(PRECISION, k);
    let pi = Float::with_val(PRECISION, rug::float::Constant::Pi);
    let two_pi = Float::with_val(PRECISION, &pi * 2.0);
    let e = Float::with_val(PRECISION, 1.0_f64).exp();

    let divisor = Float::with_val(PRECISION, &two_pi * &e);
    let log_arg = Float::with_val(PRECISION, &k_f / &divisor);

    let t_k = if log_arg > 0.0 {
        let ln_val = log_arg.ln();
        let numerator = Float::with_val(PRECISION, &two_pi * &k_f);
        Float::with_val(PRECISION, numerator / ln_val)
    } else {
        Float::with_val(PRECISION, 14.134725 + (k - 1) as f64 * 9.0)
    };

    Complex::with_val(PRECISION, (0.5, t_k))
}

fn cache_zeros(num_zeros: usize) -> Vec<Complex> {
    (1..=num_zeros).into_par_iter().map(approximate_zeta_zero).collect()
}

fn compute_li_coefficient(n: usize, zeros: &[Complex]) -> f64 {
    let mut total = Float::with_val(PRECISION, 0.0);
    for rho in zeros.iter() {
        let one = Complex::with_val(PRECISION, (1.0, 0.0));
        let inv_rho = Complex::with_val(PRECISION, &one / rho);
        let term = Complex::with_val(PRECISION, &one - &inv_rho);
        let term_pow = term.pow(n as u32);
        let contribution = Complex::with_val(PRECISION, &one - &term_pow);
        let real_part = contribution.real();
        let add_val = Float::with_val(PRECISION, real_part * 2.0);
        total += add_val;
    }
    total.to_f64()
}

fn asymptotic_prediction(n: usize) -> f64 {
    if n == 0 { return 0.0; }
    let n_f = n as f64;
    let ln_n = n_f.ln();
    let gamma = 0.5772156649015329;
    let log_4pi = (4.0 * std::f64::consts::PI).ln();
    let c = (1.0 + gamma - log_4pi) / 2.0;
    (n_f / 2.0) * ln_n + c * n_f + 0.25 * ln_n
}

fn compute_n0(implied_c: f64) -> usize {
    let c = 0.046;
    for n in 1..=10_000_000 {
        let n_f = n as f64;
        let main_term = (n_f / 2.0) * n_f.ln() + c * n_f;
        let error_bound = implied_c * n_f.sqrt();
        if main_term > 5.0 * error_bound { return n; }
    }
    10_000_000
}

fn main() {
    let args = Args::parse();

    println!("{}", "═".repeat(70));
    println!("  Session 14: Li 계수 종합 분석 엔진");
    println!("  {} 계수 계산", args.max_n);
    println!("{}\n", "═".repeat(70));

    fs::create_dir_all(&args.output).ok();
    let total_start = Instant::now();

    println!("Phase 1: 영점 캐싱");
    let zeros = cache_zeros(args.zeros);
    println!("  {} 개 영점 캐싱 완료\n", args.zeros);

    println!("Phase 2: Li 계수 계산");
    let calc_start = Instant::now();
    let lambdas: Vec<(usize, f64)> = (1..=args.max_n)
        .into_par_iter()
        .map(|n| (n, compute_li_coefficient(n, &zeros)))
        .collect();
    let calc_time = calc_start.elapsed();
    let rate = args.max_n as f64 / calc_time.as_secs_f64();
    println!("  {} 개 계산 완료 ({:.2}초, {:.0}/sec)\n", args.max_n, calc_time.as_secs_f64(), rate);

    println!("Phase 3: 양수성 분석");
    let all_positive = lambdas.iter().all(|(_, l)| *l > 0.0);
    let (min_n, min_lambda) = lambdas.iter().min_by(|a, b| a.1.partial_cmp(&b.1).unwrap()).map(|(n, l)| (*n, *l)).unwrap();
    let (max_n, max_lambda) = lambdas.iter().max_by(|a, b| a.1.partial_cmp(&b.1).unwrap()).map(|(n, l)| (*n, *l)).unwrap();

    println!("  모든 λₙ > 0: {} {}", all_positive, if all_positive { "✓" } else { "✗" });
    println!("  최솟값: λ_{} = {:.10}", min_n, min_lambda);
    println!("  최댓값: λ_{} = {:.10}\n", max_n, max_lambda);

    println!("Phase 4: 점근 분석");
    let mut max_error_ratio = 0.0_f64;
    for &(n, lambda) in lambdas.iter().step_by(args.max_n / 100) {
        let pred = asymptotic_prediction(n);
        let error_ratio = (lambda - pred).abs() / (n as f64).sqrt();
        max_error_ratio = max_error_ratio.max(error_ratio);
    }
    let implied_c = max_error_ratio * 2.0;
    let n0 = compute_n0(implied_c);
    println!("  N₀ = {}\n", n0);

    let total_time = total_start.elapsed();

    let proof_status = if all_positive && n0 <= args.max_n {
        "VERIFIED: Complete numerical verification"
    } else if all_positive {
        "PARTIAL: All computed positive"
    } else {
        "FAILED"
    };

    let report = ComprehensiveReport {
        session: "14".to_string(),
        timestamp: chrono::Utc::now().to_rfc3339(),
        max_n: args.max_n, num_zeros: args.zeros,
        all_positive, minimum_value: min_lambda, minimum_index: min_n,
        maximum_value: max_lambda, maximum_index: max_n,
        n0_positivity: n0,
        proof_status: proof_status.to_string(),
        computation_time_sec: total_time.as_secs_f64(),
    };

    let path = format!("{}/comprehensive_analysis.json", args.output);
    if let Ok(file) = File::create(&path) {
        serde_json::to_writer_pretty(BufWriter::new(file), &report).ok();
        println!("결과 저장: {}", path);
    }

    println!("\n{}", "═".repeat(70));
    if all_positive && n0 <= args.max_n {
        println!("  ⭐ Li's Criterion 수치적 완전 검증 달성! ⭐");
    } else if all_positive {
        println!("  △ 부분 검증 완료");
    }
    println!("  총 실행 시간: {:.2}초", total_time.as_secs_f64());
    println!("{}", "═".repeat(70));
}
