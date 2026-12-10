## Federated Computational Assets for Data-Driven Science and Engineering

**FederatedCSE** is the open companion of the position paper *Federated computational assets as basic infrastructure for data-driven science and engineering* (A. Cunha Jr, submitted to *Data-Centric Engineering*). It contains a compact engineering application profile for computational assets, the records of six audited engineering datasets, two executable lineages from data to models and validation evidence, a three-provider federation proof of concept, and every script needed to regenerate the numbers, tables and figures of the paper with one command.

<p align="center">
<img src="manuscript/figure1_problem_federation.png" width="85%" alt="Recorded evidence supports both reuse and justified recomputation; federation connects independently governed repositories">
</p>

---

### Table of Contents
- [Overview](#overview)
- [Main Ideas](#main-ideas)
- [Features](#features)
- [Demonstrations](#demonstrations)
- [Installation](#installation)
- [Reproducing the Paper](#reproducing-the-paper)
- [Paper Elements and Files](#paper-elements-and-files)
- [Repository Structure](#repository-structure)
- [Versions](#versions)
- [Third-Party Data](#third-party-data)
- [Scope and Limitations](#scope-and-limitations)
- [Authors](#authors)
- [Citing FedCSE](#citing-fedcse)
- [License](#license)
- [Institutional support](#institutional-support)
- [Funding](#funding)
- [Contact](#contact)

---

### Overview

Simulation, experimental and field data are increasingly reused to train surrogates, calibrate digital twins and validate models. Reuse fails in two ways. A group may repeat an expensive computation because an existing dataset cannot be assessed, or it may reuse data, or a model trained on them, under conditions that the evidence does not support.

The paper asks:

> *How can computational data, trained models and validation evidence remain scientifically interpretable and reusable when they are distributed across independently governed repositories?*

and takes the position that computational assets become durable scientific resources when the evidence supporting their interpretation, applicability and reuse remains connected to them. Federation, in which repositories keep their storage and governance while sharing rules to describe, link and query assets, makes this possible.

This repository is the executable side of that argument.

---

### Main Ideas

```text
Simulation, experiment or field data
        ↓
Training run
        ↓
Trained model ──── training envelope: ranges of the training parameters
        ↓
Validation run
        ↓
Validation record ── regime-specific evidence: how accurate, and where
        ↓
Federated query across independently governed repositories
        ↓
match / non-match / indeterminate, each with its reason
```

- **One record per asset, with its evidence.** Ten macro aspects (data origin, system, domain, discretization or sampling, forcing, quantities, fidelity and uncertainty, regime, volume and format, intended tasks) describe what an asset means scientifically. Every element may hold an explicit unknown.
- **Controlled relations between assets.** Datasets, runs, trained models, benchmarks, execution environments and validation records are linked by PROV-O-aligned roles such as `training-data`, `validation-target` and `revision-of`.
- **Training coverage is not validated suitability.** The training envelope (rule TE1) summarizes the ranges of parameters represented in the training data, without implying that every combination within them was sampled. Validation records, or justified error estimates, tell how accurate a model is in a requested regime.
- **Three-valued answers.** A query returns `match`, `non-match` or `indeterminate` for each record, always with a reason. Indeterminate keeps missing evidence visible.
- **Federation without centralization.** Each provider keeps its data and runs an adapter; a registry routes queries and combines answers.

---

### Features
- Engineering application profile 0.8 (JSON Schema plus executable rules) for seven asset types
- Versioned domain extensions with typed parameters, units and periodicity (turbulence, PDE surrogates, system identification, strong-motion seismology, field vibration)
- 29 canonical JSON-LD records with their migration log from profile 0.7
- Five conformance levels (structural, semantic, referential, integrity, scientific), with twenty adversarial tests
- Competency queries CQ1–CQ8 used as regression tests, translated to the OPTIMADE filter language and cross-checked with the official OPTIMADE parser
- Two-provider check and a three-provider HTTP federation with nine failure scenarios (removed, superseded, stale and conflicting records, an unavailable provider, an adapter that omits a property, an unsupported profile version)
- Export of a surrogate lineage to Workflow Run RO-Crate (Process Run Crate profile) with a round-trip check
- Readiness grades for six audited cases, each stored with its reason, source and evidence origin
- Draft pilot protocol (version 0.5) with its machine-readable statistics plan
- A registry of every number printed in the paper, recomputed and compared at each run

---

### Demonstrations

#### Six audited cases

| Case | Origin | Audited unit |
|---|---|---|
| JHTDB channel flow | Simulation | Smooth-wall DNS at Re_τ ≈ 1000 (Johns Hopkins Turbulence Database) |
| TOP | Simulation | Two-dimensional SIMP topology-optimization histories |
| BistableX | Laboratory | Experimental component of release v1.0.0 (piezoelectric bistable harvester) |
| Wiener–Hammerstein | Laboratory | Benchmark measurement of a nonlinear electronic circuit |
| ESM | Field monitoring | One processed strong-motion acceleration record (event IT-2012-0008, station NVL) |
| Real Vibrations | Field monitoring | Record rv-000145, hood acceleration of an idling car (signal not retrieved) |

All six records state data origin and system; the recurring gaps concern quantified uncertainty for the reuse task, persistent identifiers for the audited unit and reuse terms. The profile turns each gap into an explicit, queryable field.

<p align="center">
<img src="manuscript/figure3_metadata_readiness.png" width="85%" alt="Physical systems of the six audited cases and readiness grades stored in their records">
</p>

#### Connecting experimental data to an identified model (Wiener–Hammerstein)

A sixth-order linear state-space model identified by PO-MOESP with output-error refinement reaches a free-run test RMSE of 43.3 mV, against the published baseline of 43.4 mV. The serialized lineage connects the measured data, the model file and the execution script through checksums, and its training-input envelope is stored with the model.

<p align="center">
<img src="manuscript/figure2_cross_asset_contract.png" width="80%" alt="Open Wiener-Hammerstein lineage from measured data to a replayable benchmark result">
</p>

#### Why training coverage does not guarantee predictive accuracy (viscous Burgers equation)

A Fourier pseudo-spectral solver generates 1,190 parameter samples; two kernel-ridge surrogates are trained on different Reynolds-number ranges (v1 on 10 ≤ Re ≤ 25, v2 on 10 ≤ Re ≤ 50). A coverage request (CQ7) for 30 ≤ Re ≤ 45 retrieves v2, whose training data span the band. CQ8 combines that coverage condition with an illustrative accuracy requirement read from the validation records (relative error at most 2% for at least 90% of the test predictions in the band), which v2 does not meet on the available test samples. Requiring both properties belongs to this illustrative request, not to the profile: a validation-only request could retrieve a model validated outside its training envelope.

<p align="center">
<img src="manuscript/figure5_surrogate_lineage.png" width="85%" alt="Training coverage and validated suitability are separate questions">
</p>

#### Numeric values carry their representation

The same interval means different things as observed extrema, a declared domain, an uncertainty interval stated by the source or a training envelope. A search tolerance belongs to the request, and a nominal value without a bound does not enter numeric matching. The JHTDB Re_τ series shows how each representation decides a search condition.

<p align="center">
<img src="manuscript/figure4_three_valued_query.png" width="80%" alt="Observed extrema, uncertainty intervals and declared domains decide numeric clauses differently">
</p>

---

### Installation

Python 3.11 or later is required (the results were produced with Python 3.13).

1. Clone the repository:
   ```bash
   git clone https://github.com/americocunhajr/FedCSE.git
   cd FedCSE
   ```
2. Create a virtual environment and install the exact versions used for the paper:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r code/requirements.lock
   ```
   `code/requirements.txt` lists the direct dependencies with minimum versions, if you prefer a lighter install.

---

### Reproducing the Paper

Run every step whose inputs are in the repository:

```bash
cd code
../.venv/bin/python verify_release.py --mode reviewer
```

Reviewer mode regenerates the records, queries, federation runs, RO-Crate export, Burgers lineage, figures and tables, runs the test suite and writes `code/outputs/release_verification.json`. The exit status is nonzero if any step fails. In our runs the Burgers campaign took about 90 seconds and the whole verification about two and a half minutes.

The two Wiener–Hammerstein steps need the benchmark measurement file, which is not redistributed because the source states no data licence. In reviewer mode they are reported as skipped and their committed outputs are checked against `RELEASE_MANIFEST.json`. To run them, fetch the file through the official loader and repeat:

```bash
../.venv/bin/python verify_step01.py     # downloads with nonlinear_benchmarks 1.0.1 and checks its SHA-256
../.venv/bin/python verify_release.py --mode reviewer
```

Individual steps can also be run on their own (from `code/`, with the virtual environment active). The full list, with arguments and order, is in `verify_release.py`; for example:

| Step | Command |
|---|---|
| Burgers solver, surrogates and validation evidence | `python surrogate_lineage.py` |
| Three-valued competency queries | `python step06_three_valued_query.py --records outputs/step06/candidate_records --queries outputs/step06/frozen_queries.json --out outputs/step06` |
| Three-provider HTTP federation | `python federation_lineage.py` |
| Workflow Run RO-Crate export | `python export_rocrate.py` |
| Schema, conformance and adversarial tests | `python validate_records.py` |
| Figures 1–5 | `python figures.py` |
| Numbers printed in the paper | `python check_manuscript.py` |

The paper's LaTeX source is not part of this repository. `check_manuscript.py` therefore rebuilds the registry of printed numbers from the regenerated outputs and compares it with `code/outputs/manuscript_numbers.json`.

---

### Paper Elements and Files

| Paper element | File(s) |
|---|---|
| Profile 0.8 JSON Schema; controlled vocabularies | `code/engineering_asset_profile_v0.8.schema.json`, `code/fcaprofile/vocabulary.py` |
| Versioned domain extensions (typed parameters) | `code/domain_extensions/` |
| Training envelope (rule TE1, formerly E1) and its states | `code/fcaprofile/envelope.py` |
| Five conformance levels; adversarial tests, including the periodic-coordinate envelope test | `code/fcaprofile/conformance.py`, `code/tests/test_adversarial.py`, `code/outputs/conformance_report.json` |
| Migration 0.7 to 0.8 (rules M1–M10) and its log | `code/migrate_v08.py`, `code/outputs/step04/migration_v08.json` |
| The 29 canonical records (JSON-LD) | `code/outputs/step05/canonical_records/` |
| Capability matrix (Table 1) and prior-art protocol | `code/prior_art_matrix.json`, `code/docs/PRIOR_ART_SEARCH_PROTOCOL.md` |
| Crosswalk to DataCite, schema.org/Croissant, PROV-O | `code/docs/CROSSWALK.md` |
| Competency queries CQ1–CQ8 (Table 2) and outcomes | `code/competency_queries_cq-v0.6.json`, `code/outputs/step06/` |
| Interface semantics and filter translation | `code/docs/INTERFACE_SEMANTICS.md`, `code/level1_interface_spec_v0.6.json` |
| Official OPTIMADE parser cross-check | `code/outputs/step06/official_backend_check.json` |
| Two-provider check | `code/federation_check.py`, `code/outputs/step06/federation_check.json` |
| Three-provider HTTP lineage federation and failure scenarios | `code/federation_lineage.py`, `code/outputs/federation/lineage_federation.json` |
| Workflow Run RO-Crate export of surrogate v2 and its check | `code/export_rocrate.py`, `code/outputs/rocrate/` |
| Six audited cases (Table 6); readiness rubric; Figure 3b cells with evidence origin | `code/docs/READINESS_RUBRIC.md`, `code/outputs/step11/readiness_from_records.{json,csv}` |
| Reuse assessments (Table 7) | `code/reuse_assessments.json` |
| Open W–H baseline, replay and graph checks (Fig. 2) | `code/outputs/step01/` |
| JHTDB Re_τ analysis (Fig. 4) and fidelity statement | `code/outputs/step07/`, `code/governance.py` |
| Burgers lineage (Fig. 5): solver, refinement, surrogates, validation evidence, controlled comparison | `code/surrogate_lineage.py`, `code/outputs/surrogate/` |
| Record and response excerpts | `code/outputs/listings/` |
| Pilot protocol (Table 8) and statistics plan | `code/PILOT_PROTOCOL.md`, `manuscript/pilot_statistics_plan.json` |
| Curator review form | `CURATOR_REVIEW_FORM.md` |
| Figures 1–5 (drawn at the printed width of 144 mm) | `code/figures.py`, `manuscript/figure*.{pdf,png}` |
| Replay of the illustrative SIMP cantilever (Fig. 3a) | `code/check_simp_replay.py`, `code/outputs/simp_replay.json` |
| Numbers printed in the paper, with their sources | `code/outputs/manuscript_numbers.json` |
| Environment, seeds, external sources, verification modes | `code/docs/ENVIRONMENT.md`, `code/requirements.lock` |
| References audit and reference check | `code/docs/REFERENCES_AUDIT.md`, `code/docs/REFERENCE_CHECK_v38.md` |
| Generated LaTeX tables | `code/tables.py`, `manuscript/tables/` |
| Third-party sources not redistributed | `SOURCES_NOT_REDISTRIBUTED.json`, `THIRD_PARTY.md` |
| File list with SHA-256 | `RELEASE_MANIFEST.json` |

---

### Repository Structure

```text
FedCSE/
│
├── README.md                     # this document
├── LICENSE                       # MIT licence (code)
├── LICENSE-CC-BY-4.0.md          # CC BY 4.0 (records, documentation, figures)
├── CITATION.cff
├── THIRD_PARTY.md                # terms of third-party material
├── SOURCES_NOT_REDISTRIBUTED.json
├── RELEASE_MANIFEST.json         # every file with SHA-256
├── CURATOR_REVIEW_FORM.md
│
├── code/
│   ├── verify_release.py         # one command for the whole paper
│   ├── run_checks.sh
│   ├── fcaprofile/               # profile reference implementation
│   ├── domain_extensions/        # versioned community extensions
│   ├── engineering_asset_profile_v0.8.schema.json
│   ├── level1_interface_spec_v0.6.json
│   ├── competency_queries_cq-v0.6.json
│   ├── step0*_*.py, ...          # pipeline steps (see verify_release.py)
│   ├── surrogate_lineage.py      # Burgers lineage
│   ├── federation_lineage.py     # three-provider HTTP federation
│   ├── export_rocrate.py         # Workflow Run RO-Crate export
│   ├── figures.py, tables.py
│   ├── tests/                    # unit, adversarial and semantics tests
│   ├── docs/                     # interface semantics, crosswalk, rubric, environment
│   ├── audits/                   # audit sheets and redistributable sources
│   └── outputs/                  # regenerated records, results and checks
│
├── manuscript/
│   ├── figure1_problem_federation.{pdf,png} ... figure5_surrogate_lineage.{pdf,png}
│   ├── tables/                   # generated LaTeX tables
│   ├── pilot_statistics_plan.json
│   ├── audit/                    # source manifest and redistributable sources
│   └── results/                  # audit results used by the figures
│
└── logo/                         # logos used in this README
```

---

### Versions

| Component | Version |
|---|---|
| Engineering application profile | 0.8.0 (changes from 0.7 in `code/CHANGELOG_PROFILE.md`) |
| Level 1 interface | 0.6.0 |
| Competency query set | cq-v0.6 (CQ1–CQ8) |
| Pilot protocol | 0.5 (draft, not yet registered) |

Identifiers of the form `urn:fca:...` and `urn:dce:domain-extension:...` are local to this repository and are not externally resolvable.

---

### Third-Party Data

Third-party material is redistributed only where its stated terms allow it:

- the JHTDB Re_τ series (ODC-By) and the ESM waveform (CC BY 3.0) are included with attribution;
- the Wiener–Hammerstein measurements are fetched by the official loader, and the model predictions on its test inputs are regenerated locally;
- the BistableX archive is referenced by its DOI, [10.5281/zenodo.15174157](https://doi.org/10.5281/zenodo.15174157);
- the Real Vibrations signal was not retrieved.

`THIRD_PARTY.md` records each decision, and `SOURCES_NOT_REDISTRIBUTED.json` lists every withheld file with its URL or DOI and SHA-256, so the same bytes can be retrieved and verified. These are distribution decisions, not legal assessments.

---

### Scope and Limitations

- The six audited records are the author's annotations of public sources, selected purposively. They do not certify the data, the physics or any licence, and they do not estimate prevalence across repositories.
- Both lineages were produced in this work. The Burgers surrogate is a small kernel model on a one-dimensional problem, and its 2% requirement is illustrative.
- The federation runs locally on one machine, and all adapters share one author. Agreement between independently written adapters is the subject of the pilot protocol.
- The interface uses a subset of the OPTIMADE filter language; it is not a conformant OPTIMADE API, and no institutional deployment is claimed.

---

### Authors
- Americo Cunha Jr (LNCC & UERJ)

---

### Citing FedCSE

If you use **FedCSE** in your research, please cite the paper and this repository:

> **A. Cunha Jr**, *Federated computational assets as basic infrastructure for data-driven science and engineering*, submitted to *Data-Centric Engineering*, 2026.

```bibtex
@misc{CunhaJr2026FedCSE,
   author       = {A. {Cunha~Jr}},
   title        = {{FedCSE}: Federated Computational Assets for Data-Driven Science and Engineering},
   year         = {2026},
   howpublished = {GitHub repository},
   url          = {https://github.com/americocunhajr/FedCSE},
}
```

Machine-readable citation metadata are in `CITATION.cff`. The paper's Data Availability Statement names the commit of this repository that it used.

---

### License

The code in **FedCSE** is released under the MIT license; see the LICENSE file for details. Records, documentation and figures written for this work are released under CC BY 4.0 (`LICENSE-CC-BY-4.0.md`). Third-party material keeps its own terms (`THIRD_PARTY.md`). All new code contributions must be made under the MIT license.

<img src="logo/mit_license_red.png" width="10%">

---

### Institutional support

<img src="logo/logo_lncc.png" width="25%"> &nbsp; &nbsp; <img src="logo/logo_uerj.png" width="13%">

---

### Funding

<img src="logo/faperj.png" width="20%"> &nbsp; &nbsp; <img src="logo/cnpq.png" width="20%"> &nbsp; &nbsp; <img src="logo/capes.png" width="10%">

---

### Contact
For any questions or further information, please contact:

- Americo Cunha Jr: americo@lncc.br
