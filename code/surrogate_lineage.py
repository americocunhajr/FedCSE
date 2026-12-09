#!/usr/bin/env python3
"""
surrogate_lineage.py
====================

A simulation-to-surrogate lineage on the viscous Burgers equation.

Why this script exists
----------------------
The paper argues that a trained model inherits its validity from the data
it was trained on.  The Wiener-Hammerstein lineage (step 1) shows the
relation contract on a linear model of measured data.  This script shows
the case that motivates the profile: simulations generate a training
database (a design of experiments), a learned surrogate is fitted, the
surrogate's validity domain is inherited from the training records, an
independent validation run measures its error inside and outside that
domain, and a revised surrogate extends the domain.  Every step is written
as a profile record, so the lineage uses all eight canonical relation roles
except evaluation-benchmark (which the W-H lineage exercises), and the
validation records are annotated with the "validates" shortcut that the
canonicalizer rewrites (rule I3).

Physics and numerics
--------------------
Nondimensional viscous Burgers equation on a periodic domain,

    u_t + u u_x = Re^{-1} u_xx,   x in [0, 2 pi),   t in [0, 1],

with initial condition u0 = sin x + b sin(2x + phi), rescaled to unit
root-mean-square value, so Re = u_rms L / nu with u_rms = 1 and L = 1.
Fourier pseudo-spectral discretization with N = 1024 modes and 2/3
dealiasing; fourth-order exponential time differencing (ETDRK4, Kassam and
Trefethen 2005) with dt = 1e-3.  Discretization error is estimated by
refinement (2N, dt/2) on the samples with the largest Re.

Design of experiments
---------------------
    train-a      400 samples, Re ~ U[10, 25]
    train-b      400 samples, Re ~ U[25, 50]
    test         390 samples, Re ~ U[10, 75]   (independent seeds)
    b ~ U[0, 1], phi ~ U[0, 2 pi) for every sample.

Surrogate
---------
Gaussian-kernel ridge regression from (b, cos phi, sin phi, ln Re) to
u(x, 1) on 64 equispaced points.  Kernel width and ridge parameter are
chosen by 4-fold cross-validation on train-a only and kept fixed:

    model v1  trained on train-a
    model v2  trained on train-a and train-b (revision of v1)

Validity domain (rule V1)
-------------------------
Unless a steward declares otherwise, a trained model's validity domain is
the per-parameter hull of the observed parameter ranges of its training
data, read from the training-data records through the generating run.
The hull states where the model interpolates; it is not an error bound.
The validation record supplies the error evidence inside and outside it.

Outputs (outputs/surrogate)
---------------------------
    data/*.npz            solver output and the three learning splits
    models/*.npz          surrogate parameters
    records/*.jsonld      14 profile records of the lineage
    results.json          every number quoted in the paper
    figure5_data.json     binned errors and an example profile for Figure 5

Usage
-----
    python surrogate_lineage.py

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import json
from pathlib import Path

import numpy as np

from fcaprofile import records as R
from fcaprofile import vocabulary as V

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs/surrogate"
P = "urn:fca:burgers:"
NAMESPACE = "urn:dce:domain-extension:pde-surrogate:0.2"
REGISTRY = None                                  # loaded in main()

N_GRID, DT, T_END = 1024, 1e-3, 1.0
STORE_ARCHIVE, STORE_LEARN = 256, 64           # stored points per field
DESIGN = {"train-a": (400, 10.0, 25.0), "train-b": (400, 25.0, 50.0),
          "test": (390, 10.0, 75.0)}
MASTER_SEED = 20261205
GRID_GAMMA = (0.1, 0.3, 1.0, 3.0, 10.0)
GRID_ALPHA = (1e-8, 1e-6, 1e-4, 1e-2)
BOOT = 2000
CQ7_BAND = (30.0, 45.0)
# Illustrative engineering requirement used by CQ8 (not an engineering standard):
# at least 90 % of the test predictions in the regime have relative L2 error <= 2 %.
THRESHOLD, REQUIRED_FRACTION = 0.02, 0.90
CONTROL_SEEDS = tuple(range(10))                 # sample-size-controlled diagnostic
CONTROL_N = 400
CONTROL_SEED_BASE = 7000
REFINE_PER_SPLIT = 8


# ======================================================================
# 1. Solver
# ======================================================================
def initial_condition(b, phi, n=N_GRID):
    x = 2 * np.pi * np.arange(n) / n
    u = np.sin(x)[None] + b[:, None] * np.sin(2 * x[None] + phi[:, None])
    return u / np.sqrt(np.mean(u ** 2, axis=1, keepdims=True))


def _etdrk4(nu, n, dt, m=32):
    """ETDRK4 coefficients by contour integrals (Kassam and Trefethen 2005)."""
    k = np.fft.rfftfreq(n, 1.0 / n)
    lin = -np.outer(nu, k ** 2)
    e, e2 = np.exp(dt * lin), np.exp(dt * lin / 2)
    r = np.exp(1j * np.pi * (np.arange(1, m + 1) - .5) / m)
    lr = dt * lin[..., None] + r
    q = dt * np.real(np.mean((np.exp(lr / 2) - 1) / lr, axis=-1))
    f1 = dt * np.real(np.mean((-4 - lr + np.exp(lr) * (4 - 3 * lr + lr ** 2)) / lr ** 3, axis=-1))
    f2 = dt * np.real(np.mean((2 + lr + np.exp(lr) * (-2 + lr)) / lr ** 3, axis=-1))
    f3 = dt * np.real(np.mean((-4 - 3 * lr - lr ** 2 + np.exp(lr) * (4 - lr)) / lr ** 3, axis=-1))
    return k, e, e2, q, f1, f2, f3


def solve(u0, re, t_end=T_END, dt=DT, chunk=200):
    """Integrate a batch of initial conditions; one Reynolds number per row."""
    out = np.empty_like(u0)
    n = u0.shape[1]
    for s in range(0, len(u0), chunk):
        k, e, e2, q, f1, f2, f3 = _etdrk4(1.0 / re[s:s + chunk], n, dt)
        keep = (k < n / 3).astype(float)                       # 2/3 dealiasing
        g = -0.5j * k * keep

        def nonlin(v):
            return g * np.fft.rfft(np.fft.irfft(v * keep, n=n) ** 2)
        v = np.fft.rfft(u0[s:s + chunk])
        for _ in range(int(round(t_end / dt))):
            nv = nonlin(v)
            a = e2 * v + q * nv
            na = nonlin(a)
            b = e2 * v + q * na
            nb = nonlin(b)
            c = e2 * a + q * (2 * nb - nv)
            nc = nonlin(c)
            v = e * v + nv * f1 + 2 * (na + nb) * f2 + nc * f3
        out[s:s + chunk] = np.fft.irfft(v, n=n)
    return out


# ======================================================================
# 2. Design of experiments and simulation campaign
# ======================================================================
def draw_design():
    seeds = dict(zip(DESIGN, np.random.SeedSequence(MASTER_SEED).spawn(len(DESIGN))))
    design = {}
    for name, (n, lo, hi) in DESIGN.items():
        rng = np.random.default_rng(seeds[name])
        design[name] = {"b": rng.uniform(0, 1, n), "phi": rng.uniform(0, 2 * np.pi, n),
                        "re": rng.uniform(lo, hi, n)}
    return design


def simulate(design):
    names = list(design)
    b = np.concatenate([design[k]["b"] for k in names])
    phi = np.concatenate([design[k]["phi"] for k in names])
    re = np.concatenate([design[k]["re"] for k in names])
    split = np.concatenate([np.full(len(design[k]["re"]), i) for i, k in enumerate(names)])
    u_end = solve(initial_condition(b, phi), re)
    return {"b": b, "phi": phi, "re": re, "split": split, "split_names": np.array(names),
            "u_end": u_end}


def _representative(idx, campaign, k=REFINE_PER_SPLIT):
    """Parameter extremes and Reynolds-number quantiles of one split."""
    re, b = campaign["re"][idx], campaign["b"][idx]
    pick = [idx[np.argmin(re)], idx[np.argmax(re)], idx[np.argmin(b)], idx[np.argmax(b)]]
    order = idx[np.argsort(re)]
    for q in (0.2, 0.4, 0.6, 0.8, 0.3, 0.5, 0.7, 0.1, 0.9):
        if len(set(pick)) >= k:
            break
        pick.append(order[int(q * (len(order) - 1))])
    return sorted(set(int(x) for x in pick))[:k]


def refinement_study(campaign, count=16):
    """Two-resolution differences: space (2N, dt), time (N, dt/2) and both (2N, dt/2).

    Cases: the `count` samples with the largest Re (the headline case set) and
    REFINE_PER_SPLIT representative samples of every split (parameter extremes
    and Re quantiles).  Differences are compared at the archived 256-point grid
    and at the 64-point surrogate grid.  A two-resolution difference estimates
    the error of the coarser solution; it is not a rigorous error bound.
    """
    names = list(DESIGN)
    cases = {"largest-Re": [int(x) for x in np.argsort(campaign["re"])[-count:]]}
    for i, name in enumerate(names):
        cases[name] = _representative(np.where(campaign["split"] == i)[0], campaign)
    every = sorted({c for v in cases.values() for c in v})
    b, phi, re = campaign["b"][every], campaign["phi"][every], campaign["re"][every]
    base = campaign["u_end"][every]
    variants = {"space": (2 * N_GRID, DT), "time": (N_GRID, DT / 2), "space-time": (2 * N_GRID, DT / 2)}
    diffs = {}
    for name, (n, dt) in variants.items():
        fine = solve(initial_condition(b, phi, n), re, dt=dt)
        for grid, pts in (("archive-256", STORE_ARCHIVE), ("surrogate-64", STORE_LEARN)):
            c, f = base[:, ::N_GRID // pts], fine[:, ::n // pts]
            diffs[(name, grid)] = np.linalg.norm(c - f, axis=1) / np.linalg.norm(f, axis=1)
    per_case = [{"sample": int(k), "split": names[int(campaign["split"][k])], "re": float(campaign["re"][k]),
                 "b": float(campaign["b"][k]),
                 **{f"{v}|{g}": float(diffs[(v, g)][j]) for (v, g) in diffs}} for j, k in enumerate(every)]
    summary = {}
    for set_name, ids in cases.items():
        rows = [c for c in per_case if c["sample"] in ids]
        summary[set_name] = {"samples": ids, "re_range": [min(r["re"] for r in rows), max(r["re"] for r in rows)],
                             **{f"{v}|{g}": {"max": max(r[f"{v}|{g}"] for r in rows),
                                             "median": float(np.median([r[f"{v}|{g}"] for r in rows]))}
                                for (v, g) in diffs}}
    head = summary["largest-Re"]["space-time|surrogate-64"]
    return {"resolution": {"base": {"N": N_GRID, "dt": DT}, **{k: {"N": n, "dt": dt} for k, (n, dt) in variants.items()}},
            "cases": per_case, "summary": summary,
            # headline numbers kept from v34 (same case set, metric and grid)
            "samples": int(count), "re_min": summary["largest-Re"]["re_range"][0],
            "re_max": summary["largest-Re"]["re_range"][1],
            "max_relative_l2": head["max"], "median_relative_l2": head["median"],
            "max_any": max(max(r[k] for k in r if "|" in k) for r in per_case),
            "note": "two-resolution differences estimate the error of the coarser solution; not an error bound"}


def replay_check(campaign, count=8):
    """Rerun stored samples from their parameters and compare the stored fields."""
    idx = np.linspace(0, len(campaign["re"]) - 1, count).astype(int)
    again = solve(initial_condition(campaign["b"][idx], campaign["phi"][idx]), campaign["re"][idx])
    diff = np.abs(again - campaign["u_end"][idx]).max()
    return {"samples": int(count), "max_abs_difference": float(diff), "passed": bool(diff < 1e-10)}


# ======================================================================
# 3. Surrogate: Gaussian-kernel ridge regression
# ======================================================================
def features(b, phi, re):
    return np.column_stack([b, np.cos(phi), np.sin(phi), np.log(re)])


def _kernel(x, y, gamma):
    d2 = (x ** 2).sum(1)[:, None] + (y ** 2).sum(1)[None] - 2 * x @ y.T
    return np.exp(-gamma * np.maximum(d2, 0.0))


def fit(x, y, gamma, alpha):
    k = _kernel(x, x, gamma)
    coef = np.linalg.solve(k + alpha * np.eye(len(x)), y)
    return {"x_train": x, "coef": coef, "gamma": gamma, "alpha": alpha}


def predict(model, x):
    return _kernel(x, model["x_train"], model["gamma"]) @ model["coef"]


def relative_error(pred, truth):
    return np.linalg.norm(pred - truth, axis=1) / np.linalg.norm(truth, axis=1)


def cross_validate(x, y, folds=4, seed=1):
    """Choose (gamma, alpha) by k-fold CV on the first training split only."""
    order = np.random.default_rng(seed).permutation(len(x))
    parts = np.array_split(order, folds)
    scores = {}
    for gamma in GRID_GAMMA:
        for alpha in GRID_ALPHA:
            errs = []
            for i in range(folds):
                tr = np.concatenate([parts[j] for j in range(folds) if j != i])
                m = fit(x[tr], y[tr], gamma, alpha)
                errs.append(np.median(relative_error(predict(m, x[parts[i]]), y[parts[i]])))
            scores[(gamma, alpha)] = float(np.mean(errs))
    (gamma, alpha), score = min(scores.items(), key=lambda kv: kv[1])
    return gamma, alpha, score


def bootstrap_median(err, seed):
    if len(err) == 0:
        return None
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(err, size=(BOOT, len(err)), replace=True), axis=1)
    return [float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))]


# ======================================================================
# 4. Records
# ======================================================================
def _macro_unknown():
    return {k: {"status": "unknown", "value": None} for k in V.MACRO_ASPECTS}


def _range(values):
    return {"eng:form": "summary", "eng:min": float(np.min(values)), "eng:max": float(np.max(values)),
            "eng:n": int(len(values)), "eng:kind": "range"}


def dataset_macro(name, n, re, points, nbytes, fidelity_text):
    src = "surrogate_lineage.py (design, solver and storage settings)"
    s = lambda value: {"status": "supported", "value": value, "evidence": src}
    return {
        "data_origin": s("simulation"),
        "system": s("1D viscous Burgers equation u_t + u u_x = Re^-1 u_xx, periodic"),
        "domain_of_definition": s({"x": "[0, 2 pi) periodic", "t": "[0, 1]",
                                   "parameters": {"b": "[0, 1]", "phi": "[0, 2 pi)",
                                                  "Re": f"[{re.min():.2f}, {re.max():.2f}]"}}),
        "discretization_or_sampling": s(f"Fourier pseudo-spectral, N = {N_GRID}, 2/3 dealiasing; "
                                        f"ETDRK4, dt = {DT}; stored on {points} equispaced points"),
        "forcing": s("unforced; u0 = sin x + b sin(2x + phi), rescaled to unit rms"),
        "quantities": s("velocity u(x, t = 1), nondimensional (unit:UNITLESS)"),
        "fidelity_and_uncertainty": {"status": "partial", "value": fidelity_text, "evidence": src},
        "regime_and_parameter_domain": s(f"Re = u_rms L / nu in [{re.min():.2f}, {re.max():.2f}]"),
        "volume_and_format": s(f"{n} samples x {points} points; NumPy npz, {nbytes} bytes"),
        "intended_tasks": s("surrogate training and validation" if name != "solver-output"
                            else "archive of the simulation campaign"),
    }


def fidelity_refinement(refinement, set_names):
    """Fidelity statement scoped to the checked cases of the named case sets."""
    ids = sorted({k for n in set_names for k in refinement["summary"][n]["samples"]})
    rows = [c for c in refinement["cases"] if c["sample"] in ids]
    stats = {k: max(r[k] for r in rows) for k in rows[0] if "|" in k}
    return {"eng:quantity": "u(x, 1) on the stored points",
            "eng:statistic": "maximum relative L2 difference between two resolutions",
            "eng:estimate": stats["space-time|surrogate-64"],
            "eng:byVariant": stats,
            "eng:uncertainty": {"eng:type": "error estimate",
                                "eng:note": "two-resolution difference; estimates the error of the coarser "
                                            "solution and is not a bound"},
            "eng:method": (f"refinement in space (N = {2 * N_GRID}), time (dt = {DT / 2}) and both, "
                           f"compared at 256 and 64 points"),
            "eng:sampleSize": len(ids), "eng:sampleIds": ids,
            "eng:scope": ("checked campaign samples only (" + ", ".join(set_names) +
                          "); not a verification of every sample"),
            "eng:computedBy": "this work"}


def fidelity_validation(stats, scope):
    return {"eng:quantity": "relative L2 prediction error of u(x, 1) on 64 points",
            "eng:statistic": "median", "eng:estimate": stats["median"],
            "eng:uncertainty": {"eng:type": "95% bootstrap interval of the median",
                                "eng:lower": stats["ci95"][0], "eng:upper": stats["ci95"][1]},
            "eng:method": f"independent test split; {BOOT} bootstrap resamples",
            "eng:sampleSize": stats["n"], "eng:scope": scope, "eng:computedBy": "this work"}


def _wilson(k, n, z=1.959963984540054):
    if n == 0:
        return None
    q = k / n
    c, h = (q + z * z / (2 * n)) / (1 + z * z / n), z * np.sqrt(q * (1 - q) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(c - h), float(c + h)]


def regime_evaluation(err, re, ids, band, seed):
    sel = (re >= band[0]) & (re <= band[1])
    e = err[sel]
    k = int((e <= THRESHOLD).sum())
    return {"eng:parameter": "eng:reynoldsNumber", "eng:band": list(band), "eng:n": int(sel.sum()),
            "eng:sampleIds": [int(x) for x in ids[sel]], "eng:sampleErrors": [float(x) for x in e],
            "eng:median": float(np.median(e)), "eng:medianInterval95": bootstrap_median(e, seed),
            "eng:p90": float(np.percentile(e, 90)), "eng:max": float(e.max()),
            "eng:threshold": THRESHOLD, "eng:countWithin": k, "eng:fractionWithin": k / int(sel.sum()),
            "eng:fractionInterval95": _wilson(k, int(sel.sum())),
            "eng:fractionIntervalMethod": "Wilson score interval (independent test samples)"}


def validation_evidence(tag, model_id, run_id, stats, regime, test_ids, test):
    return {
        "eng:intendedTask": "screening-level prediction of u(x, 1) on 64 points from (b, phi, Re)",
        "eng:model": {"eng:id": model_id, "eng:version": "1.0.0"},
        "eng:evaluationRun": run_id,
        "eng:reference": {"eng:kind": "numerical reference solution", "eng:dataset": P + "dataset:test",
                          "eng:solver": f"Fourier pseudo-spectral, N = {N_GRID}, ETDRK4, dt = {DT}",
                          "eng:fidelity": "see the refinement statement of the test split"},
        "eng:metric": {"eng:name": "relative L2 error",
                       "eng:definition": "||u_pred - u_ref||_2 / ||u_ref||_2 over 64 equispaced points",
                       "eng:normalization": "norm of the reference field of each sample"},
        "eng:evaluatedConditions": {"eng:reynoldsNumber": [float(test["re"].min()), float(test["re"].max())],
                                    "eng:modeRatio": [float(test["b"].min()), float(test["b"].max())],
                                    "eng:n": int(len(test["re"])), "eng:sampleIds": "all test-split indices 0-389"},
        "eng:summaries": {"eng:insideTrainingEnvelope": stats["inside"], "eng:outsideTrainingEnvelope": stats["outside"]},
        "eng:regimeEvaluations": [regime],
        "eng:acceptance": {"eng:metric": "relative L2 error", "eng:threshold": THRESHOLD,
                           "eng:requiredFraction": REQUIRED_FRACTION,
                           "eng:status": "illustrative requirement chosen for the demonstration, not an engineering standard"},
        "eng:uncertaintyScope": ("Bootstrap and Wilson intervals quantify sampling uncertainty conditional on the "
                                 "trained model and the test-sampling procedure; they exclude retraining, "
                                 "hyperparameter-selection and training-design variability."),
        "eng:guarantee": "empirical performance on a finite independent test set; no guarantee for future predictions",
        "eng:limitations": ["one model class and one kernel width", "64-point output grid",
                            "test parameters drawn from the same design distribution",
                            "reference fields carry the discretization error of the solver"],
    }


def _integrity(path):
    return {"eng:status": "checksum-verified", "eng:checksumAlgorithm": "SHA-256",
            "eng:checksumValue": R.sha256_file(path), "eng:localFile": str(path.relative_to(ROOT)),
            "eng:verification": {"eng:method": "recomputed by surrogate_lineage.py and by the release check",
                                 "eng:verifiedBy": "this work"},
            "eng:note": "Published with the supplement; the pipeline recomputes it."}


def build_records(files, campaign, refinement, replay, models, evidence, env):
    from fcaprofile import envelope as E
    ext = REGISTRY[NAMESPACE]
    recs = []
    extension = lambda fields: {"eng:namespace": NAMESPACE, "eng:version": ext["version"],
                                "eng:community": ext["community"], "eng:fields": fields}
    burgers_fields = {"eng:equation": "viscous Burgers, periodic", "eng:reynoldsDefinition": "u_rms L / nu, L = 1",
                      "eng:initialConditionFamily": "sin x + b sin(2x + phi), unit rms"}

    env_rec = R.new_record(P + "environment", "execution-environment",
                           "Python environment of the Burgers simulation and surrogate runs",
                           software=env, scriptSha256=R.sha256_file(Path(__file__)))
    sim = R.new_record(P + "run:simulation", "workflow-run", "Burgers simulation campaign",
                       runKind="simulation", seed=MASTER_SEED, replayCheck=replay)
    R.add_relation(sim, "execution-environment", env_rec["@id"])
    R.set_evidence(sim, "asserted", "replayable",
                   note="local URN until the supplement DOI is minted; seeds, script and environment rerun it")
    sim["eng:fidelityStatements"] = [fidelity_refinement(refinement, list(refinement["summary"]))]
    recs += [env_rec, sim]

    titles = {"solver-output": "Burgers solver output (all samples)", "train-a": "Burgers training split A",
              "train-b": "Burgers training split B", "test": "Burgers test split"}
    scope = {"solver-output": list(refinement["summary"]), "train-a": ["train-a"], "train-b": ["train-b"],
             "test": ["test", "largest-Re"]}
    for name in ("solver-output", "train-a", "train-b", "test"):
        sel = (np.ones_like(campaign["re"], bool) if name == "solver-output"
               else campaign["split"] == list(DESIGN).index(name))
        points = STORE_ARCHIVE if name == "solver-output" else STORE_LEARN
        rec = R.new_record(P + f"dataset:{name}", "dataset", titles[name], data_origin="simulation")
        R.add_relation(rec, "generated-by", sim["@id"])
        if name != "solver-output":
            R.add_relation(rec, "derived-from", P + "dataset:solver-output",
                           note="selected by split and subsampled from 256 to 64 points")
        R.set_evidence(rec, "asserted", "replayable", note="generated by the replayable campaign run")
        fid = fidelity_refinement(refinement, scope[name])
        rec["eng:macro"] = dataset_macro(name, int(sel.sum()), campaign["re"][sel], points,
                                         files[name].stat().st_size,
                                         f"two-resolution differences on {fid['eng:sampleSize']} checked samples, "
                                         f"max {fid['eng:estimate']:.1e} (space and time, 64 points)")
        values = {"reynoldsNumber": campaign["re"][sel], "modeRatio": campaign["b"][sel], "phase": campaign["phi"][sel]}
        rec["eng:parameters"] = {"eng:" + k: E.dataset_parameter(NAMESPACE, k, ext["parameters"][k], v)
                                 for k, v in values.items()}
        rec["eng:numericalFidelity"] = {"eng:grid": {"eng:nx": N_GRID}, "eng:timeStep": DT,
                                        "eng:storedPoints": points}
        rec["eng:fidelityStatements"] = [fid]
        rec["eng:domainExtension"] = extension(burgers_fields)
        rec["eng:integrity"] = _integrity(files[name])
        recs.append(rec)

    for tag, train in (("v1", ("train-a",)), ("v2", ("train-a", "train-b"))):
        run = R.new_record(P + f"run:training-{tag}", "workflow-run", f"Training run of surrogate {tag}",
                           runKind="training", hyperparameters={"kernel": "Gaussian",
                           "gamma": models[tag]["gamma"], "alpha": models[tag]["alpha"],
                           "selection": "4-fold cross-validation on train-a"})
        for name in train:
            R.add_relation(run, "training-data", P + f"dataset:{name}")
        R.add_relation(run, "execution-environment", env_rec["@id"])
        R.set_evidence(run, "asserted", "replayable")
        model = R.new_record(P + f"model:{tag}", "trained-model", f"Burgers kernel-ridge surrogate {tag}",
                             modelClass="Gaussian-kernel ridge regression",
                             inputs=["b", "cos phi", "sin phi", "ln Re"], outputs="u(x, 1) on 64 points",
                             parameterFile=str(files["model-" + tag].relative_to(ROOT)))
        R.add_relation(model, "generated-by", run["@id"])
        if tag == "v2":
            R.add_relation(model, "revision-of", P + "model:v1",
                           note="same model class and hyperparameters; training data extended to Re <= 50")
        model["eng:domainExtension"] = extension(dict(burgers_fields, **{"eng:errorMetric": "relative L2 on 64 points"}))
        model["eng:integrity"] = _integrity(files["model-" + tag])
        recs += [run, model]

        vrun = R.new_record(P + f"run:validation-{tag}", "workflow-run", f"Validation run of surrogate {tag}",
                            runKind="validation")
        R.add_relation(vrun, "input", P + "dataset:test")
        R.add_relation(vrun, "execution-environment", env_rec["@id"])
        R.set_evidence(vrun, "asserted", "replayable")
        vrec = R.new_record(P + f"validation-record:{tag}", "validation-record",
                            f"Validation of surrogate {tag} on the independent test split",
                            validationEvidence=evidence[tag])
        R.add_relation(vrec, "generated-by", vrun["@id"])
        R.add_relation(vrec, "validates", P + f"model:{tag}")         # shortcut, rewritten by rule I3
        ve = evidence[tag]
        rg = ve["eng:regimeEvaluations"][0]
        vrec["eng:fidelityStatements"] = [
            fidelity_validation(ve["eng:summaries"]["eng:insideTrainingEnvelope"], "test samples inside the training envelope"),
            fidelity_validation(ve["eng:summaries"]["eng:outsideTrainingEnvelope"], "test samples outside the training envelope"),
            {"eng:quantity": "relative L2 prediction error", "eng:statistic": "fraction of samples with error <= 2 %",
             "eng:estimate": rg["eng:fractionWithin"],
             "eng:uncertainty": {"eng:type": "95% Wilson interval", "eng:lower": rg["eng:fractionInterval95"][0],
                                 "eng:upper": rg["eng:fractionInterval95"][1]},
             "eng:method": "independent test split", "eng:sampleSize": rg["eng:n"],
             "eng:scope": "test samples with 30 <= Re <= 45", "eng:computedBy": "this work"}]
        recs += [vrun, vrec]

    for rec in recs:
        rec["eng:assetType"] = R.asset_type_of(rec)
        rec.setdefault("eng:macro", _macro_unknown())
    index = {r["@id"]: r for r in recs}
    for tag in ("v1", "v2"):
        m = index[P + f"model:{tag}"]
        m["eng:trainingEnvelope"] = E.inherit(m, index, REGISTRY)
    return recs


# ======================================================================
# 6. Main
# ======================================================================
def _inside(model_split_names, campaign_split, design, test):
    """Test samples inside the per-parameter hull of the model's training splits."""
    sel = np.isin(campaign_split, [list(DESIGN).index(n) for n in model_split_names])
    ok = np.ones(len(test["re"]), bool)
    for key in ("re", "b"):
        lo, hi = design[key][sel].min(), design[key][sel].max()
        ok &= (test[key] >= lo) & (test[key] <= hi)
    return ok


def _stats(err, seed):
    return {"n": int(len(err)), "median": float(np.median(err)) if len(err) else None,
            "p90": float(np.percentile(err, 90)) if len(err) else None,
            "ci95": bootstrap_median(err, seed)}


def controlled_comparison(x, learn, gamma, alpha, test_x, test):
    """Sample-size-controlled diagnostic: 400 samples drawn from A and B together.

    Separates the effect of the training envelope (Re up to 50) from the
    effect of training-set size (400 versus 800 samples).  Kernel and ridge
    parameters stay fixed; each seed draws a new subset; the test split is the
    same independent split used for v1 and v2.
    """
    xab = np.vstack([x["train-a"], x["train-b"]])
    yab = np.vstack([learn["train-a"]["u"], learn["train-b"]["u"]])
    re_ab = np.concatenate([learn["train-a"]["re"], learn["train-b"]["re"]])
    band = (test["re"] >= CQ7_BAND[0]) & (test["re"] <= CQ7_BAND[1])
    low = (test["re"] >= 10.0) & (test["re"] <= 25.0)
    rows = []
    for seed in CONTROL_SEEDS:
        sub = np.random.default_rng(CONTROL_SEED_BASE + seed).choice(len(xab), CONTROL_N, replace=False)
        m = fit(xab[sub], yab[sub], gamma, alpha)
        err = relative_error(predict(m, test_x), test["u"])
        rows.append({"seed": CONTROL_SEED_BASE + seed, "re_envelope": [float(re_ab[sub].min()), float(re_ab[sub].max())],
                     "median_cq7_band": float(np.median(err[band])), "p90_cq7_band": float(np.percentile(err[band], 90)),
                     "fraction_within_cq7_band": float((err[band] <= THRESHOLD).mean()),
                     "median_re_10_25": float(np.median(err[low]))})
    keys = [k for k in rows[0] if k not in ("seed", "re_envelope")]
    summary = {k: {"mean": float(np.mean([r[k] for r in rows])), "sd": float(np.std([r[k] for r in rows], ddof=1)),
                   "min": float(min(r[k] for r in rows)), "max": float(max(r[k] for r in rows))} for k in keys}
    return {"n_train": CONTROL_N, "seeds": len(rows), "runs": rows, "summary": summary,
            "note": "diagnostic only; no canonical records are made for these fits"}


def main():
    global REGISTRY
    from fcaprofile import envelope as E
    REGISTRY = E.load_registry()
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    (OUT / "models").mkdir(parents=True, exist_ok=True)
    design = draw_design()
    campaign = simulate(design)
    refinement = refinement_study(campaign)
    replay = replay_check(campaign)
    assert replay["passed"], replay

    files = {"solver-output": OUT / "data/solver_output.npz"}
    np.savez(files["solver-output"], b=campaign["b"], phi=campaign["phi"], re=campaign["re"],
             split=campaign["split"], split_names=campaign["split_names"],
             u_end=campaign["u_end"][:, ::N_GRID // STORE_ARCHIVE])
    learn = {}
    for i, name in enumerate(DESIGN):
        sel = campaign["split"] == i
        learn[name] = {"b": campaign["b"][sel], "phi": campaign["phi"][sel], "re": campaign["re"][sel],
                       "u": campaign["u_end"][sel][:, ::N_GRID // STORE_LEARN]}
        files[name] = OUT / f"data/{name}.npz"
        np.savez(files[name], **learn[name])
        # The split is derived from the archived solver output: check it.
        archived = np.load(files["solver-output"])["u_end"][sel][:, ::STORE_ARCHIVE // STORE_LEARN]
        assert np.array_equal(archived, learn[name]["u"])

    x = {k: features(v["b"], v["phi"], v["re"]) for k, v in learn.items()}
    gamma, alpha, cv_score = cross_validate(x["train-a"], learn["train-a"]["u"])
    models = {"v1": fit(x["train-a"], learn["train-a"]["u"], gamma, alpha),
              "v2": fit(np.vstack([x["train-a"], x["train-b"]]),
                        np.vstack([learn["train-a"]["u"], learn["train-b"]["u"]]), gamma, alpha)}
    training = {"v1": ("train-a",), "v2": ("train-a", "train-b")}
    test = learn["test"]
    test_ids = np.arange(len(test["re"]))
    validation, per_sample, evidence = {}, {}, {}
    for i, (tag, m) in enumerate(models.items()):
        files["model-" + tag] = OUT / f"models/surrogate_{tag}.npz"
        np.savez(files["model-" + tag], **{k: np.asarray(v) for k, v in m.items()})
        err = relative_error(predict(m, x["test"]), test["u"])
        inside = _inside(training[tag], campaign["split"], campaign, test)
        validation[tag] = {"inside": _stats(err[inside], 100 + i), "outside": _stats(err[~inside], 200 + i),
                           "outsideRe": [float(test["re"][~inside].min()), float(test["re"][~inside].max())]
                           if (~inside).any() else None}
        validation[tag]["regime"] = regime_evaluation(err, test["re"], test_ids, CQ7_BAND, 300 + i)
        evidence[tag] = validation_evidence(tag, P + f"model:{tag}", P + f"run:validation-{tag}",
                                            validation[tag], validation[tag]["regime"], test_ids, test)
        per_sample[tag] = err
    control = controlled_comparison(x, learn, gamma, alpha, x["test"], test)
    band = (test["re"] >= CQ7_BAND[0]) & (test["re"] <= CQ7_BAND[1])
    low = (test["re"] >= 10.0) & (test["re"] <= 25.0)
    control["reference"] = {tag: {"n_train": 400 if tag == "v1" else 800,
                                  "median_cq7_band": float(np.median(per_sample[tag][band])),
                                  "p90_cq7_band": float(np.percentile(per_sample[tag][band], 90)),
                                  "fraction_within_cq7_band": float((per_sample[tag][band] <= THRESHOLD).mean()),
                                  "median_re_10_25": float(np.median(per_sample[tag][low]))} for tag in models}

    env = R.capture_environment(("numpy",))
    recs = build_records(files, campaign, refinement, replay, models, evidence, env)
    issues = R.validate_records(recs) + E.envelope_issues(recs, REGISTRY)
    if issues:
        raise ValueError(issues)
    for old in (OUT / "records").glob("*.jsonld"):
        old.unlink()
    R.save_records(recs, OUT / "records")

    # Binned medians for Figure 5 and an example profile inside v2, outside v1
    edges = np.arange(10.0, 75.0 + 1e-9, 5.0)
    bins = [{"lo": float(lo), "hi": float(hi), "n": int(((test["re"] >= lo) & (test["re"] < hi)).sum()),
             **{tag: float(np.median(per_sample[tag][(test["re"] >= lo) & (test["re"] < hi)]))
                for tag in models}}
            for lo, hi in zip(edges[:-1], edges[1:])]
    j = int(np.argmin(np.abs(test["re"] - 42.0) + 10 * np.abs(test["b"] - 0.6)))
    example = {"re": float(test["re"][j]), "b": float(test["b"][j]), "phi": float(test["phi"][j]),
               "x": (2 * np.pi * np.arange(STORE_LEARN) / STORE_LEARN).tolist(),
               "truth": test["u"][j].tolist(),
               **{tag: predict(models[tag], x["test"][j:j + 1])[0].tolist() for tag in models},
               "error": {tag: float(per_sample[tag][j]) for tag in models}}
    index = {r["@id"]: r for r in recs}
    envelope = {tag: index[P + f"model:{tag}"]["eng:trainingEnvelope"]["eng:parameters"]["eng:reynoldsNumber"]
                for tag in models}
    regime = {tag: {k.removeprefix("eng:"): v for k, v in validation[tag]["regime"].items()
                    if k not in ("eng:sampleIds", "eng:sampleErrors")} for tag in models}
    R.write_json(OUT / "figure5_data.json", {"bins": bins, "example": example, "regime": regime,
                                             "requirement": {"threshold": THRESHOLD, "fraction": REQUIRED_FRACTION},
                                             "envelope": {k: [v["eng:min"], v["eng:max"]] for k, v in envelope.items()}})
    results = {"design": {k: {"n": v[0], "re": [v[1], v[2]]} for k, v in DESIGN.items()},
               "solver": {"N": N_GRID, "dt": DT, "t_end": T_END, "method": "Fourier pseudo-spectral, ETDRK4"},
               "refinement": refinement, "replay": replay,
               "hyperparameters": {"gamma": gamma, "alpha": alpha, "cv_median_relative_l2": cv_score},
               "envelope": {k: [v["eng:min"], v["eng:max"]] for k, v in envelope.items()},
               "envelope_status": {tag: index[P + f"model:{tag}"]["eng:trainingEnvelope"]["eng:status"] for tag in models},
               "validation": {tag: {k: v for k, v in validation[tag].items() if k != "regime"} for tag in models},
               "regime": regime, "requirement": {"threshold": THRESHOLD, "fraction": REQUIRED_FRACTION},
               "control": control, "records": len(recs),
               "roles": sorted({e["eng:role"] for r in recs for e in r["eng:relations"]}),
               "cq7_band": list(CQ7_BAND)}
    R.write_json(OUT / "results.json", results)
    print(f"Burgers lineage: {len(recs)} records; refinement max {refinement['max_relative_l2']:.1e} "
          f"(any case/variant {refinement['max_any']:.1e}); CQ7 band n = {regime['v1']['n']}: "
          f"v1 median {regime['v1']['median']:.4f}, v2 median {regime['v2']['median']:.4f}, "
          f"v2 fraction <= 2 % {regime['v2']['fractionWithin']:.4f}")


if __name__ == "__main__":
    main()
