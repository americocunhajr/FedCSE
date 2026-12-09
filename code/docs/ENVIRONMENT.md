# Computational environment and verification

## Environment used for the reported results

| Item | Value |
|---|---|
| Python | CPython 3.13.18 |
| Operating system | Linux 6.18 (x86_64, glibc 2.39) |
| Numerical libraries | numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2 |
| Other pinned packages | `requirements.lock` (pip freeze of a clean virtual environment built from `requirements.txt`) |
| Hardware | one CPU; no GPU used |

The pipeline was also run with numpy 2.5.3 (system environment): every Burgers result,
query outcome, readiness cell, federation outcome and RO-Crate check was identical.

## Random seeds and determinism

* Burgers design: `numpy.random.SeedSequence(20261205)` spawns one stream per split
  (`surrogate_lineage.py`, `MASTER_SEED`); bootstrap intervals use fixed seeds set in
  `surrogate_lineage.py` (`bootstrap_median`, `regime_evaluation`); the seeds are not stored in the records.
* Sample-size-controlled comparison: seeds 7000-7009 (`CONTROL_SEED_BASE`, `CONTROL_SEEDS`).
* SIMP cantilever (Figure 3a): no random operations.
* W-H identification: deterministic (subspace identification and output-error refinement).
* JHTDB analysis: deterministic.

## Computational assumptions

* Burgers solver: Fourier pseudo-spectral, N = 1024, 2/3 dealiasing, ETDRK4 with
  dt = 1e-3 to t = 1; refinement differences are estimates of discretization error,
  not bounds.
* Kernel ridge regression: Gaussian kernel; width and ridge parameter fixed by
  cross-validation on split A.
* Federation tests run three HTTP services on 127.0.0.1 on one machine.

## Required external sources

| Source | Needed by | How to obtain |
|---|---|---|
| Wiener-Hammerstein measurement file | `verify_step01.py`, `check_wh_graph.py`, W-H graph tests | Not redistributed (no data licence stated). `python verify_step01.py` fetches it through the official loader `nonlinear_benchmarks` 1.0.1 into `data/loader_cache/` and checks its SHA-256 against `outputs/step01/metrics.json`. |

Everything else needed by the pipeline is in the supplement. Third-party files used only
as audit evidence are listed with URL and SHA-256 in `SOURCES_NOT_REDISTRIBUTED.json`.

## Verification modes

`verify_release.py --mode reviewer` (public supplement) runs every step whose inputs are
present. Steps that need the W-H measurement file are reported as `skipped` with the
reason, and their committed outputs are compared with `RELEASE_MANIFEST.json`. The
manuscript-number step rebuilds the registry of printed numbers from the regenerated
outputs and compares it with `outputs/manuscript_numbers.json`.

`verify_release.py --mode full` (author workspace) requires every step to run and pass,
the installed packages to match `requirements.lock`, and the guarded file
`step01_wh_trained_model.py` to keep its SHA-256. It checks the numbers in the paper
source against the outputs.

Each step is labelled `regenerate` (recomputes results from inputs),
`verify-archived` (checks committed artifacts), or a combination. The report is
`outputs/release_verification.json`; the exit status is nonzero when a required step fails.

## Measured execution times (full mode, one CPU)

Burgers campaign and surrogates about 78 s; schema, conformance and 96 unit tests about
20 s; three-provider HTTP federation about 6 s; figures about 4 s; all other steps under
2 s each. Total about 2 minutes. Times are from `outputs/release_verification.json` of the
last run and vary with hardware.

## Byte reproducibility

Rerunning reviewer mode on the extracted supplement reproduces 312 of 321 manifest
files byte for byte. The others are the Burgers environment record and the files that
embed it or its digest (the record stores the capture time of the environment), a log,
and the two reports that record the reviewer state (W-H integrity incomplete because the
measurement file is withheld; four W-H tests skipped).
