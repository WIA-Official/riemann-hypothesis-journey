/*!
Session 14: 점근 분석 및 검증기
*/

use clap::Parser;
use rayon::prelude::*;
use rug::ops::Pow;
use rug::{Complex, Float};
use serde::{Deserialize, Serialize};
use std::fs::File;
use std::io::BufWriter;
use std::time::Instant;

const PRECISION: u32 = 256;

#[derive(Parser, Debug)]
#[command(author, version, about = "Asymptotic formula verifier")]
struct Args {
    #[arg(short, long, default_value_t = 100_000)]
    max_n: usize,
    #[arg(short, long, default_value_t = 1000)]
    samples: usize,
    #[arg(short, long, default_value = "../results")]
    output: String,
}

#[derive(Serialize, Deserialize, Debug)]
struct AsymptoticReport {
    max_n: usize,
    num_samples: usize,
    max_relative_error: f64,
    mean_relative_error: f64,
    n0_positivity: usize,
    conclusion: String,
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

fn find_n0_positivity(implied_c: f64) -> usize {
    for n in 1..=10_000_000 {
        let n_f = n as f64;
        let main = (n_f / 2.0) * n_f.ln();
        let error_bound = implied_c * n_f.sqrt();
        if main > 10.0 * error_bound { return n; }
    }
    10_000_000
}

fn main() {
    let args = Args::parse();
    println!("Session 14: 점근 공식 검증기\n");

    let zeros = cache_zeros(2000);
    println!("영점 캐싱 완료\n");

    let gamma = 0.5772156649015329;
    let log_4pi = (4.0 * std::f64::consts::PI).ln();
    let c = (1.0 + gamma - log_4pi) / 2.0;
    println!("c = {:.10}\n", c);

    let sample_points: Vec<usize> = (0..args.samples)
        .map(|i| 1 + i * args.max_n / args.samples)
        .collect();

    let start = Instant::now();
    let comparisons: Vec<(usize, f64, f64)> = sample_points.par_iter()
        .map(|&n| {
            let lambda = compute_li_coefficient(n, &zeros);
            let pred = asymptotic_prediction(n);
            let rel_err = if pred.abs() > 1e-10 { (lambda - pred).abs() / pred.abs() } else { 0.0 };
            (n, lambda, rel_err)
        })
        .collect();

    println!("계산 완료 ({:.2}초)\n", start.elapsed().as_secs_f64());

    let max_rel = comparisons.iter().map(|c| c.2).fold(0.0_f64, f64::max);
    let mean_rel = comparisons.iter().map(|c| c.2).sum::<f64>() / comparisons.len() as f64;
    let max_error_sqrt = comparisons.iter().map(|c| (c.1 - asymptotic_prediction(c.0)).abs() / (c.0 as f64).sqrt()).fold(0.0_f64, f64::max);
    let implied_c = max_error_sqrt * 2.0;
    let n0 = find_n0_positivity(implied_c);

    println!("최대 상대 오차: {:.4}%", max_rel * 100.0);
    println!("평균 상대 오차: {:.4}%", mean_rel * 100.0);
    println!("N₀ = {}\n", n0);

    std::fs::create_dir_all(&args.output).ok();
    let report = AsymptoticReport {
        max_n: args.max_n, num_samples: comparisons.len(),
        max_relative_error: max_rel, mean_relative_error: mean_rel,
        n0_positivity: n0,
        conclusion: if n0 <= args.max_n { "SUCCESS".to_string() } else { "PARTIAL".to_string() }
    };

    let path = format!("{}/asymptotic_comparison.json", args.output);
    if let Ok(file) = File::create(&path) {
        serde_json::to_writer_pretty(BufWriter::new(file), &report).ok();
        println!("결과 저장: {}", path);
    }
}
