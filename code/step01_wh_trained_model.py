#!/usr/bin/env python3
"""
step01_wh_trained_model.py
==========================

Referee issues addressed
------------------------
#1  The central claim (data -> trained model -> benchmark) was never
    instantiated.  This script trains an open, fully reproducible LTI
    state-space model on the Wiener-Hammerstein (W-H) benchmark and writes
    the complete lineage as profile records:

        dataset --training-data--> training run --generated-by-- trained model
        trained model --input--> evaluation run --evaluation-benchmark--> definition
        benchmark result --generated-by--> evaluation run

    It also fills the trained model's VALIDITY DOMAIN (input amplitude and
    frequency band seen in training) and checks how much of the test input
    lies inside it.

#2  The published 43.4 mV LTI baseline was not reproduced.  This script
    reproduces an LTI baseline with open tools and quantifies the effect of
    the estimation prefix that differs between the official loader
    (raw samples [5200, 105200)) and the public MATLAB code ([0, 105200)).

Method (pedagogical, no black boxes)
------------------------------------
1. PO-MOESP subspace identification (Verhaegen, 1994) gives A and C from
   block-Hankel matrices, an LQ factorisation and an SVD.
2. Linear least squares gives B, D and the initial state.
3. Optional output-error refinement minimises the FREE-RUN simulation
   error, which is the benchmark metric.
4. Evaluation: the first 50 test samples initialise the state (benchmark
   rule); RMSE is computed on the remaining 78,750 samples.

Data
----
  --source loader     the official loader `nonlinear_benchmarks` (v1.0.1)
                      downloads WienerHammerBenchMark.mat (run on your machine)
  --source synthetic  a simulated W-H system with the same sampling and split,
                      ONLY to test the code; every output is flagged
                      "SYNTHETIC DEMO" and must not enter the manuscript

Outputs (in --out, default outputs/step01)
------------------------------------------
  metrics.json            RMSE of every variant, validity domain, in-domain fraction
  summary.md              the table to paste into Section 4.1
  model_<variant>.npz     model parameters (A, B, C, D, means, Ts)
  records/*.jsonld        profile records of the full lineage
  fig_wh_test_window.pdf  measured vs simulated output (with --plot)

Usage
-----
  python step01_wh_trained_model.py --source loader --refine --plot
  python step01_wh_trained_model.py --source synthetic --refine --plot   # code test

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, signal

from fcaprofile import records as R

# ----------------------------------------------------------------------
# Benchmark constants (official loader v1.0.1)
# ----------------------------------------------------------------------
FS = 51200.0                         # sampling frequency [Hz] -> Ts = 19.53125 us
LOADER_TRAIN = (5200, 105200)        # 100,000 estimation samples
LOADER_TEST = (105200, 184000)       # 78,800 test samples
MATLAB_TRAIN = (0, 105200)           # prefix used by the public MATLAB baseline
N_INIT = 50                          # test samples reserved for state initialisation
PUBLISHED_RMSE_MV = 43.4             # Schoukens et al. (2026), Table 6, LTI state-space
DATA_URL = ("http://www.ee.kth.se/~hjalmars/ifac_tc11_benchmarks/"
            "2009_wienerhammerstein/WienerHammerBenchMark.mat")


# ======================================================================
# 1. DATA
# ======================================================================
def load_benchmark(source, seed=0, data_dir=None):
    """Return a dict with the RAW record (u, y), Ts and provenance fields."""
    if source == "loader":
        try:
            import nonlinear_benchmarks as nlb
        except ImportError:
            sys.exit("Install the official loader first:  pip install nonlinear_benchmarks")
        if data_dir:
            Path(data_dir).mkdir(parents=True, exist_ok=True)
        options = {"dir_placement": data_dir, "url": DATA_URL.replace("http:", "https:")}
        mat_path = nlb.WienerHammerBenchMark(data_file_locations=True, **options)
        full = nlb.WienerHammerBenchMark(train_test_split=False, **options)
        train, test = nlb.WienerHammerBenchMark(**options)
        assert len(full.u) == 188000 and len(train.u) == 100000 and len(test.u) == 78800
        np.testing.assert_array_equal(train.u, full.u[slice(*LOADER_TRAIN)])
        np.testing.assert_array_equal(test.u, full.u[slice(*LOADER_TEST)])
        return {"u": np.asarray(full.u, float).ravel(),
                "y": np.asarray(full.y, float).ravel(),
                "Ts": float(full.sampling_time),
                "sha256": R.sha256_file(mat_path),
                "source_file": str(mat_path),
                "url": DATA_URL,
                "origin": "experiment",
                "synthetic": False}
    if source == "synthetic":
        u, y = simulate_synthetic_wh(seed=seed)
        return {"u": u, "y": y, "Ts": 1.0 / FS, "sha256": R.sha256_bytes(y.tobytes()),
                "source_file": "generated in memory", "url": None,
                "origin": "synthetic", "synthetic": True}
    raise ValueError(f"unknown source '{source}'")


def simulate_synthetic_wh(n=188000, seed=0):
    """A Wiener-Hammerstein system resembling the benchmark (for code tests only).

    u -> G1 (3rd-order Chebyshev I) -> soft saturation -> G2 (3rd-order
    inverse Chebyshev) -> y, plus 1 mV white measurement noise.
    """
    rng = np.random.default_rng(seed)
    nyq = FS / 2
    b_in, a_in = signal.butter(6, 10e3 / nyq)               # band-limited excitation
    u = signal.lfilter(b_in, a_in, rng.standard_normal(n))
    u *= 0.6 / np.std(u)
    b1, a1 = signal.cheby1(3, 0.5, 4.4e3 / nyq)
    b2, a2 = signal.cheby2(3, 40.0, 5.0e3 / nyq)
    x = signal.lfilter(b1, a1, u)
    w = np.tanh(1.8 * x) / 1.8                               # static nonlinearity
    y = signal.lfilter(b2, a2, w) + 1e-3 * rng.standard_normal(n)
    return u, y


# ======================================================================
# 2. IDENTIFICATION
# ======================================================================
def hankel(x, start, rows, cols):
    """Block-Hankel matrix (SISO): H[r, c] = x[start + r + c]."""
    idx = start + np.arange(rows)[:, None] + np.arange(cols)[None, :]
    return x[idx]


def po_moesp(u, y, order, block_rows):
    """PO-MOESP subspace identification of A and C.

    Steps
      1. Past/future Hankel matrices  Up, Uf, Yp, Yf  (block_rows rows each).
      2. LQ factorisation of  [Uf; Up; Yp; Yf]  (via QR of the transpose).
      3. The block L32 spans the extended observability matrix Gamma;
         its singular values reveal the model order (look for a gap).
      4. C = first row of Gamma;  A from the shift property of Gamma.
    """
    i = block_rows
    j = len(u) - 2 * i + 1
    W = np.vstack([hankel(u, i, i, j),          # Uf  (future inputs)
                   hankel(u, 0, i, j),          # Up  (past inputs)
                   hankel(y, 0, i, j),          # Yp  (past outputs)
                   hankel(y, i, i, j)])         # Yf  (future outputs)
    Rfac = np.linalg.qr(W.T / np.sqrt(j), mode="r")   # W^T = Q R  ->  W = R^T Q^T
    L = Rfac.T                                          # lower-triangular factor
    L32 = L[3 * i:4 * i, i:3 * i]                       # future outputs vs past data
    Usvd, svals, _ = np.linalg.svd(L32)
    gamma = Usvd[:, :order] * np.sqrt(svals[:order])    # extended observability
    C = gamma[:1, :]
    A = np.linalg.lstsq(gamma[:-1, :], gamma[1:, :], rcond=None)[0]
    return A, C, svals


def observability_rows(A, C, n_samples):
    """Matrix whose k-th row is C A^k (free response to each initial state)."""
    rows = np.empty((n_samples, A.shape[0]))
    v = C[0].copy()
    for k in range(n_samples):
        rows[k] = v
        v = v @ A
    return rows


def forced_response(A, B, C, D, u):
    """Output from zero initial state, computed with a fast IIR filter.

    For a SISO system, y = C (zI - A)^-1 B u + D u is a transfer function;
    scipy.signal.lfilter evaluates it in compiled code.
    """
    num, den = signal.ss2tf(A, B, C, D)
    return signal.lfilter(num[0], den, u)


def estimate_b_d_x0(A, C, u, y):
    """With A and C fixed, y is LINEAR in (x0, B, D): solve by least squares.

        y(k) = C A^k x0 + sum_m B_m * [response of (A, e_m, C) to u](k) + D u(k)
    """
    n = A.shape[0]
    columns = [observability_rows(A, C, len(u))]                 # x0 part
    for m in range(n):                                            # B part
        e_m = np.zeros((n, 1))
        e_m[m, 0] = 1.0
        columns.append(forced_response(A, e_m, C, np.zeros((1, 1)), u)[:, None])
    columns.append(u[:, None])                                    # D part
    Phi = np.hstack(columns)
    theta = np.linalg.lstsq(Phi, y, rcond=None)[0]
    return theta[n:2 * n].reshape(n, 1), theta[2 * n:].reshape(1, 1), theta[:n]


def refine_output_error(A, B, C, D, u, y, skip=200, max_nfev=300):
    """Output-error refinement: minimise the FREE-RUN simulation error.

    The model is reparameterised as a transfer function b(q)/a(q) and the
    coefficients are tuned with scipy.optimize.least_squares, starting
    from the subspace estimate.  Unstable candidates are rejected.

    Note: with a broadband Gaussian-like input, PO-MOESP already lands close
    to the best linear approximation, so refinement may change the RMSE only
    in the second decimal.  Report both numbers either way.
    """
    num, den = signal.ss2tf(A, B, C, D)
    b0, a0 = num[0], den
    n_b = len(b0)

    def residual(theta):
        b, a = theta[:n_b], np.r_[1.0, theta[n_b:]]
        if np.max(np.abs(np.roots(a))) >= 1.0:
            return np.full(len(y) - skip, 1e3)       # reject unstable models
        return (y - signal.lfilter(b, a, u))[skip:]

    sol = optimize.least_squares(residual, np.r_[b0, a0[1:]], x_scale="jac",
                                 max_nfev=max_nfev)
    b, a = sol.x[:n_b], np.r_[1.0, sol.x[n_b:]]
    if np.max(np.abs(np.roots(a))) >= 1.0:
        print("  refinement ended unstable; keeping the subspace model")
        return A, B, C, D, {"stable": False, "optimizer_success": bool(sol.success),
                            "nfev": sol.nfev, "message": sol.message}
    A2, B2, C2, D2 = signal.tf2ss(b, a)
    return A2, B2, C2, D2, {"stable": True, "optimizer_success": bool(sol.success),
                            "nfev": sol.nfev, "message": sol.message,
                            "training_skip": skip, "training_cost": float(sol.cost)}


# ======================================================================
# 3. EVALUATION (benchmark rule: free run, first 50 samples initialise)
# ======================================================================
def free_run_rmse(A, B, C, D, u, y, n_init=N_INIT):
    """Initial state from the first n_init samples, then free-run simulation.

    Returns RMSE on samples n_init.. end, the simulated output and x0.
    """
    y_forced = forced_response(A, B, C, D, u)
    O = observability_rows(A, C, len(u))
    x0 = np.linalg.lstsq(O[:n_init], (y - y_forced)[:n_init], rcond=None)[0]
    y_hat = y_forced + O @ x0
    err = (y - y_hat)[n_init:]
    return float(np.sqrt(np.mean(err ** 2))), y_hat, x0


# ======================================================================
# 4. VALIDITY DOMAIN of the trained model
# ======================================================================
def validity_domain(u_train, Ts, power_fraction=0.99):
    """Input conditions seen during training.

    Outside these ranges the model is extrapolating.  Recorded as typed
    intervals so that a Level 1 query can test containment.
    """
    f, P = signal.welch(u_train, fs=1.0 / Ts, nperseg=8192)
    cum = np.cumsum(P) / np.sum(P)
    tail = (1.0 - power_fraction) / 2.0
    f_lo = float(f[np.searchsorted(cum, tail)])
    f_hi = float(f[np.searchsorted(cum, 1.0 - tail)])
    return {
        "input_amplitude": {"form": "interval", "lower": float(u_train.min()),
                            "upper": float(u_train.max()), "unit": "unit:V"},
        "input_rms": {"form": "exact", "value": float(np.sqrt(np.mean(u_train ** 2))),
                      "unit": "unit:V"},
        "input_band": {"form": "interval", "lower": f_lo, "upper": f_hi,
                       "unit": "unit:HZ",
                       "note": f"band holding {power_fraction:.0%} of input power"},
        "sampling_time": {"form": "exact", "value": Ts, "unit": "unit:SEC"},
    }


def in_domain_fraction(u_test, domain):
    lo = domain["input_amplitude"]["lower"]
    hi = domain["input_amplitude"]["upper"]
    return float(np.mean((u_test >= lo) & (u_test <= hi)))


# ======================================================================
# 5. ONE COMPLETE EXPERIMENT (one estimation prefix)
# ======================================================================
def fit_and_evaluate(data, train_slice, order, block_rows, refine, detrend):
    u, y = data["u"], data["y"]
    u_tr, y_tr = u[slice(*train_slice)].copy(), y[slice(*train_slice)].copy()
    u_te, y_te = u[slice(*LOADER_TEST)].copy(), y[slice(*LOADER_TEST)].copy()

    # Mean removal with TRAINING means only (as in the public MATLAB code)
    mu_u, mu_y = (u_tr.mean(), y_tr.mean()) if detrend else (0.0, 0.0)
    u_tr, y_tr, u_te, y_te = u_tr - mu_u, y_tr - mu_y, u_te - mu_u, y_te - mu_y

    A, C, svals = po_moesp(u_tr, y_tr, order, block_rows)
    B, D, _ = estimate_b_d_x0(A, C, u_tr, y_tr)
    out = {"singular_values": svals[:2 * order].tolist()}

    rmse, _, _ = free_run_rmse(A, B, C, D, u_te, y_te)
    out["subspace"] = {"rmse_mV": 1e3 * rmse, "model": (A, B, C, D)}

    if refine:
        A2, B2, C2, D2, ok = refine_output_error(A, B, C, D, u_tr, y_tr)
        rmse2, y_hat, _ = free_run_rmse(A2, B2, C2, D2, u_te, y_te)
        out["output_error"] = {"rmse_mV": 1e3 * rmse2, "model": (A2, B2, C2, D2),
                               "refinement": ok, "y_hat": y_hat}
    else:
        _, y_hat, _ = free_run_rmse(A, B, C, D, u_te, y_te)
        out["subspace"]["y_hat"] = y_hat

    out.update(mu_u=float(mu_u), mu_y=float(mu_y), u_train=u_tr, u_test=u_te, y_test=y_te)
    return out


# ======================================================================
# 6. PROFILE RECORDS: the full lineage
# ======================================================================
def build_records(data, primary, method, rmse_mv, domain, in_dom, model_file,
                  model_sha, script_sha, env):
    tag = "demo-" if data["synthetic"] else ""
    P = f"urn:fca:wh:{tag}"
    recs = []

    ds = R.new_record(P + "dataset", "dataset",
                      "Wiener-Hammerstein benchmark: measured input/output",
                      data_origin=data["origin"], sourceURL=data["url"],
                      sha256=data["sha256"], samplingTime_s=data["Ts"],
                      isSyntheticDemo=data["synthetic"],
                      identityStatus="partial: URL and checksum, no dataset PID")
    bdef = R.new_record(P + "benchmark-definition", "benchmark-definition",
                        "W-H benchmark: official split and free-run RMSE",
                        split={"estimation": list(LOADER_TRAIN), "test": list(LOADER_TEST),
                               "indexing": "raw samples, half-open [start, end)"},
                        metric="free-run RMSE; first 50 test samples initialise the state",
                        loader="nonlinear_benchmarks 1.0.1")
    envr = R.new_record(P + "environment", "execution-environment",
                        "Python environment of this training/evaluation run",
                        software=env, scriptSha256=script_sha)

    run_tr = R.new_record(P + "run:training", "workflow-run",
                          f"Training run: {method}, order {primary['order']}",
                          runKind="training", seed=0,
                          estimationSlice=list(primary["train_slice"]),
                          detrend="training mean removed and restored")
    R.add_relation(run_tr, "training-data", ds["@id"],
                   note=f"raw samples {primary['train_slice']}")
    R.add_relation(run_tr, "execution-environment", envr["@id"])
    R.set_evidence(run_tr, "asserted", "replayable",
                   note="local URN until the supplement DOI is minted; "
                        "script, environment and data checksum suffice to rerun")

    model = R.new_record(P + "trained-model", "trained-model",
                         f"LTI state-space model (order {primary['order']}, {method})",
                         modelClass="discrete-time LTI state space, SISO",
                         parameterFile=model_file, parameterSha256=model_sha,
                         validityDomain=domain,
                         testInputInsideTrainingAmplitude=in_dom)
    R.add_relation(model, "generated-by", run_tr["@id"])

    run_ev = R.new_record(P + "run:evaluation", "workflow-run",
                          "Evaluation run: free-run simulation on the test split",
                          runKind="evaluation")
    R.add_relation(run_ev, "input", model["@id"])
    R.add_relation(run_ev, "input", ds["@id"], note=f"test samples {LOADER_TEST}")
    R.add_relation(run_ev, "evaluation-benchmark", bdef["@id"])
    R.add_relation(run_ev, "execution-environment", envr["@id"])
    R.set_evidence(run_ev, "asserted", "replayable")

    result = R.new_record(P + "benchmark-result", "benchmark-result",
                          "Test RMSE of the open LTI model",
                          value=round(rmse_mv, 1), unit="unit:MilliV",
                          isSyntheticDemo=data["synthetic"])
    R.add_relation(result, "generated-by", run_ev["@id"])

    # The published baseline: same definition, but its run cannot be resolved
    run_pub = R.new_record(P + "run:published-evaluation", "workflow-run",
                           "Published LTI evaluation (MATLAB ssest, 6 states)",
                           runKind="evaluation",
                           citation="Schoukens et al. (2026) Data-Centric Engineering 7:e40, Table 6",
                           estimationSlice=list(MATLAB_TRAIN))
    R.add_relation(run_pub, "evaluation-benchmark", bdef["@id"])
    R.add_relation(run_pub, "input", ds["@id"], note=f"raw samples {MATLAB_TRAIN}")
    R.set_evidence(run_pub, "asserted", "reconstructable",
                   note="public MATLAB code; proprietary toolbox; no run identifier")
    res_pub = R.new_record(P + "benchmark-result:published", "benchmark-result",
                           "Published LTI baseline", value=PUBLISHED_RMSE_MV,
                           unit="unit:MilliV")
    R.add_relation(res_pub, "generated-by", run_pub["@id"])

    recs += [ds, bdef, envr, run_tr, model, run_ev, result, run_pub, res_pub]
    return recs


# ======================================================================
# 7. OPTIONAL FIGURE
# ======================================================================
def plot_test_window(res, Ts, out_stem, synthetic, n_show=1500):
    from fcaprofile import style
    fig = style.figure_mm(style.WIDTH_DOUBLE_MM, 55)
    ax1 = fig.add_axes([0.07, 0.42, 0.9, 0.5])
    ax2 = fig.add_axes([0.07, 0.12, 0.9, 0.22], sharex=ax1)
    k = np.arange(N_INIT, N_INIT + n_show)
    t_ms = 1e3 * k * Ts
    y, y_hat = res["y_test"], res["y_hat"]
    ax1.plot(t_ms, 1e3 * y[k], color=style.INK, lw=0.6, label="measured")
    ax1.plot(t_ms, 1e3 * y_hat[k], color=style.ORIGIN_COLOR["simulation"], lw=0.6,
             label="LTI model (free run)")
    ax1.set_ylabel("y (mV)")
    ax1.tick_params(labelbottom=False)
    ax1.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2)
    ax2.plot(t_ms, 1e3 * (y[k] - y_hat[k]), color=style.INK_SECONDARY, lw=0.5)
    ax2.set_ylabel("error (mV)")
    ax2.set_xlabel("time from start of test split (ms); first 50 samples used for initialisation")
    style.panel_label(ax1, "a")
    style.panel_label(ax2, "b")
    if synthetic:
        style.watermark_demo(fig)
    return style.save(fig, out_stem)


# ======================================================================
# 8. MAIN
# ======================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", choices=["loader", "synthetic"], default="loader")
    ap.add_argument("--data-dir", default="data/loader_cache", help="official loader cache; may contain previously verified source bytes")
    ap.add_argument("--order", type=int, default=6, help="model order (MATLAB baseline: 6)")
    ap.add_argument("--block-rows", type=int, default=20, help="Hankel block rows (> order)")
    ap.add_argument("--refine", action="store_true", help="output-error refinement")
    ap.add_argument("--no-detrend", action="store_true", help="keep the data means")
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--out", default="outputs/step01")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = load_benchmark(args.source, data_dir=args.data_dir)
    if data["synthetic"]:
        print("*** SYNTHETIC DEMO: results test the code only; do not report them ***")
    print(f"raw record: {len(data['u'])} samples, Ts = {data['Ts'] * 1e6:.5f} us, "
          f"sha256 = {data['sha256'][:16]}...")

    # --- Two estimation prefixes, same test split --------------------
    variants = {"loader_prefix": LOADER_TRAIN, "matlab_prefix": MATLAB_TRAIN}
    results, table = {}, []
    for name, tr in variants.items():
        print(f"\n[{name}] estimation samples {tr}: identifying ...")
        res = fit_and_evaluate(data, tr, args.order, args.block_rows,
                               args.refine, not args.no_detrend)
        res["train_slice"], res["order"] = tr, args.order
        results[name] = res
        sv = np.array(res["singular_values"])
        print("  singular values (order selection):", np.round(sv / sv[0], 4))
        for method in ("subspace", "output_error"):
            if method in res:
                r = res[method]["rmse_mV"]
                print(f"  {method:13s} test RMSE = {r:7.2f} mV "
                      f"(published LTI: {PUBLISHED_RMSE_MV} mV)")
                table.append({"variant": name, "estimation_slice": list(tr),
                              "method": method, "rmse_mV": round(r, 2),
                              "delta_vs_published_mV": round(r - PUBLISHED_RMSE_MV, 2)})

    # --- Primary model: official loader prefix, best available method --
    primary = results["loader_prefix"]
    method = "output_error" if "output_error" in primary else "subspace"
    A, B, C, D = primary[method]["model"]
    model_file = out / "model_loader_prefix.npz"
    np.savez(model_file, A=A, B=B, C=C, D=D, mu_u=primary["mu_u"], mu_y=primary["mu_y"],
             Ts=data["Ts"], order=args.order, method=method)
    model_sha = R.sha256_file(model_file)
    domain = validity_domain(data["u"][slice(*LOADER_TRAIN)], data["Ts"])
    domain["interpretation"] = "Observed raw-input training envelope; not a bound on prediction error. Welch band uses equal 0.5% power tails."
    in_dom = in_domain_fraction(data["u"][slice(*LOADER_TEST)], domain)
    print(f"\nvalidity domain: amplitude [{domain['input_amplitude']['lower']:.3f}, "
          f"{domain['input_amplitude']['upper']:.3f}] V, 99% band "
          f"[{domain['input_band']['lower']:.0f}, {domain['input_band']['upper']:.0f}] Hz; "
          f"test samples inside training amplitude: {100 * in_dom:.2f}%")

    # --- Records -------------------------------------------------------
    env = R.capture_environment(("numpy", "scipy", "nonlinear_benchmarks"))
    script_sha = R.sha256_file(__file__)
    recs = build_records(data, primary, method, primary[method]["rmse_mV"], domain,
                         in_dom, model_file.name, model_sha, script_sha, env)
    problems = R.validate_records(recs)
    print("record validation:", "OK" if not problems else problems)
    R.save_records(recs, out / "records")

    # --- Metrics and the summary table for the manuscript --------------
    details = {}
    for variant, fit in results.items():
        details[variant] = {"singular_values": fit["singular_values"],
                            "singular_value_ratios": (np.array(fit["singular_values"][:-1]) / np.array(fit["singular_values"][1:])).tolist(),
                            "mu_u": fit["mu_u"], "mu_y": fit["mu_y"]}
        for name in ("subspace", "output_error"):
            if name not in fit:
                continue
            a, b, c, d = fit[name]["model"]
            score, prediction, initial_state = free_run_rmse(a, b, c, d, fit["u_test"], fit["y_test"])
            path = out / f"model_{variant}_{name}.npz"
            np.savez(path, A=a, B=b, C=c, D=d, mu_u=fit["mu_u"], mu_y=fit["mu_y"],
                     Ts=data["Ts"], x0_test=initial_state, y_hat_test=prediction + fit["mu_y"])
            details[variant][name] = {"rmse_mV": 1000*score, "model_file": path.name,
                "sha256": R.sha256_file(path), "spectral_radius": float(max(abs(np.linalg.eigvals(a)))),
                "refinement": fit[name].get("refinement")}
    metrics = {"synthetic_demo": data["synthetic"], "isSyntheticDemo": data["synthetic"],
               "data_sha256": data["sha256"], "details": details,
               "raw_samples": len(data["u"]), "scored_test_samples": LOADER_TEST[1]-LOADER_TEST[0]-N_INIT,
               "initialization": "Least squares from first 50 test inputs and outputs; no later test output used for fitting",
               "order": args.order, "block_rows": args.block_rows,
               "detrend": not args.no_detrend, "variants": table,
               "published_rmse_mV": PUBLISHED_RMSE_MV, "validity_domain": domain,
               "test_inside_training_amplitude": in_dom, "environment": env}
    R.write_json(out / "metrics.json", metrics)
    lines = ["| Estimation slice (raw) | Method | Test RMSE (mV) | Difference to 43.4 mV |",
             "|---|---|---|---|"]
    for row in table:
        lines.append(f"| [{row['estimation_slice'][0]}, {row['estimation_slice'][1]}) | "
                     f"{row['method']} | {row['rmse_mV']:.2f} | "
                     f"{row['delta_vs_published_mV']:+.2f} |")
    if data["synthetic"]:
        lines.insert(0, "**SYNTHETIC DEMO - do not report these numbers.**\n")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if args.plot:
        res = dict(primary)
        res["y_hat"] = primary[method]["y_hat"]
        paths = plot_test_window(res, data["Ts"], out / "fig_wh_test_window",
                                 data["synthetic"])
        print("figure:", ", ".join(str(p) for p in paths))
    print(f"\nwrote {out}/metrics.json, summary.md, {len(recs)} records")


if __name__ == "__main__":
    main()
