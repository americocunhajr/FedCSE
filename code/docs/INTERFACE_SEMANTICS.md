# Level 1 interface 0.6: query semantics and translation

Moved from Appendix A of the manuscript (v34). Machine-readable specification:
`code/level1_interface_spec_v0.6.json`. Filter strings and per-record outcomes:
`code/outputs/step06/query_report.md` and `code/outputs/step06/frozen_queries.json`.

## Operations

`GET /capabilities`, `GET /assets/{id}` (JSON-LD), `GET /assets?filter=...`.
The interface uses a subset of the OPTIMADE filter language over provider-specific
properties prefixed `_eng_`. It is not a conformant OPTIMADE API: it implements the
filter grammar subset that the official parser accepts and the Mongo transformer
translates; it does not implement the OPTIMADE endpoints, response envelope or
provider registration.

## Numeric representations

| Kind | Meaning | Source in the record |
|---|---|---|
| `range` | Extrema of a finite set of observed samples | summary with `kind: range` |
| `uncertain` | One value known only to lie in an interval | approximate value with a tolerance stated by the source, or an interval with `kind: uncertain` |
| `declared` | A continuous set of conditions declared by a steward | interval with `kind: declared` |
| `envelope-complete` | Training envelope from all training records (rule TE1) | `eng:trainingEnvelope`, status complete |
| `envelope-partial` | Training envelope from the resolved training records only | status partial |

A tolerance on an `approximate` value is a bound: the record asserts that the value lies in
`[value - tolerance, value + tolerance]`. It must come from the source (for example a stated
uncertainty) and is never a search tolerance. A search tolerance belongs to the request: a user
who looks for "about 1000, give or take 50" submits the band [950, 1050]. An `approximate` value
without a tolerance is read as the reported value. A nominal or target value that the source
states without a bound (for example "Re_tau of about 1000") is kept in the regime text and does
not enter numeric matching. Guaranteed bounds of a continuous set of conditions use
`kind: declared`.

## Clauses (three-valued, strong Kleene logic)

| Clause | Question | range | uncertain | declared | envelope |
|---|---|---|---|---|---|
| `within` | Do all values lie in the band? | contained: T; disjoint: F; partial: F (an extremum is a sample outside) | contained: T; disjoint: F; partial: U | contained: T; otherwise F | not a value: error |
| `overlaps` | Does some value lie in the band? | disjoint: F; an extremum in the band: T; band strictly between extrema: U | contained: T; disjoint: F; partial: U | any intersection: T | not a value: error |
| `covers`, `envelope_covers` | Does the domain contain the whole band? | contains: T; else F | disjoint: F; else U | contains: T; else F | complete: contains T, else F; partial interval: contains T, else U; partial periodic arc: U unless the arc spans the full period |
| `accuracy` | In this band and metric, is the fraction of test errors below the threshold at least the required fraction? | Only a regime evaluation of exactly the requested band and metric decides; otherwise U |

A missing unit, or a unit or quantity kind different from the requested one, gives U.
`NOT U = U`. `EXISTS` evaluates every recorded target; an unresolved target contributes U.

## World assumption

Open world (default): an unrecorded fact is unknown. Closed world: an unrecorded
relation is absent. A property that does not apply to a record (e.g. `Re_tau` of a
circuit model) is not applicable, and a clause on it is false.

## Relations and denormalization

Relations are stored on activities. Canonicalization rewrites annotator shortcuts:
I1 infers a model's training data through its generating training run; I2 infers a
result's benchmark through its evaluation run; I3 infers a validation record's target
through its validation run. A relation clause on a linked record requires the provider
to copy the linked property into the queried record (denormalization). Each copy carries
`eng:denormalizedFrom` with the identifier and version of its source record; a registry
flags a copy whose source version has changed (`stale-denormalized`).

The CQ8 accuracy clause reads the materialized property
`_eng_acc_re_30_45_rl2_0p02`, computed from the validation record that targets the
model and stamped with that record's identifier and version.

## Translation to filter pairs

Each three-valued query becomes two OPTIMADE filters:
DEFINITELY (matches) and POSSIBLY (matches and indeterminate candidates). Their
difference is the indeterminate set. `IS UNKNOWN` carries missing values. For
`envelope_covers`, DEFINITELY requires a usable envelope status, containment and the
requested unit; POSSIBLY adds partial or unknown status, unknown unit and unit mismatch.
`code/step06_three_valued_query.py` compares every translated filter pair with the
evaluator on the canonical records; `code/check_optimade_backend.py` runs the filters
through the official OPTIMADE parser and Mongo transformer on a local mongomock backend.
Both establish agreement on those records only, not a general equivalence of filters
and evaluator, and not OPTIMADE API conformance.

Periodic parameters (for example the phase of the Burgers initial condition) are
summarized by the shortest covering arc. The nesting of partial envelopes does not hold
on a circle, so `fcaprofile.envelope.covers` returns U for a partial arc unless it spans
the full period (`tests/test_adversarial.py::PeriodicEnvelope`). Periodic envelopes are
not exposed as flat filter properties.

## Federation checks

- Two providers (`code/federation_check.py`): different local formats and adapters,
  one registry; all record-query outcomes agree with the central evaluation; an adapter
  that omits a property is detected.
- Three providers over local HTTP (`code/federation_lineage.py`): training data at A,
  models at B, validation records at C; CQ7 and CQ8 resolved across providers; nine
  failure scenarios with expected outcomes and diagnostics. Local multi-provider proof
  of concept on one machine, one author; not an institutional deployment.
