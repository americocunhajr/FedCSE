#!/usr/bin/env python3
"""Competency queries CQ1-CQ8 (query set cq-v0.6, Level 1 interface v0.6).

Each query has a natural-language question, a formal predicate over the
projected canonical fields, the curator's expected outcomes (written from the
records before the evaluator runs) and the computed outcomes; check scripts
compare all of them.

CQ1  "resolved" was dropped from the question: no identifier-resolution
     predicate exists.  The Re_tau clause carries quantity kind and unit.
CQ2  separates reconstructable generation (method and inputs described) from
     replayable execution (script, inputs and environment rerun): only these
     two reproducibility grades match, and the answer reports which one holds.
     Run identity no longer substitutes for reproducibility.
CQ3  asks for undetermined training permission; prohibited training is a
     different answer, reported as a non-match with its reason.
CQ4  is a training-coverage query: does a turbulence model's recorded
     training envelope cover Re_tau = 1000?  It says nothing about accuracy.
CQ5  persistent benchmark lineage; the canonical records hold no positive
     case, so a separate controlled fixture exercises it (tests).
CQ6  legacy proxies whose bytes are not verified; the answer distinguishes a
     missing checksum, a checksum not recomputed and a failed verification.
     An unknown integrity state stays indeterminate; "not-applicable" (no
     distributed bytes) is a non-match.
CQ7  training-envelope discovery for Burgers surrogates (30 <= Re <= 45).
CQ8  CQ7 plus evidence: at least 90 % of the test predictions with
     30 <= Re <= 45 have relative L2 error <= 2 %.  Thresholds are
     illustrative engineering requirements, not standards.  Missing
     validation evidence is indeterminate unless another clause fails.
     For filter translation the provider materializes the empirical fraction
     for this requirement (property _eng_acc_re_30_45_rl2_0p02), stamped with
     the validation record and its version (eng:denormalizedFrom).
"""
import copy
import json
from pathlib import Path

from fcaprofile import records as R
from fcaprofile import vocabulary as V

ROOT = Path(__file__).resolve().parent
QUERY_SET = "cq-v0.6"
TURBULENCE = 'urn:dce:domain-extension:turbulence:0.1'
PDE_SURROGATE = 'urn:dce:domain-extension:pde-surrogate:0.2'
CQ7_BAND = [30.0, 45.0]
REQUIREMENT = {"threshold": 0.02, "minFraction": 0.90, "metric": "relative L2 error"}
ACC_PROP = "eng:acc_re_30_45_rl2_0p02"
# Integrity states in which bytes exist but are not verified
NOT_VERIFIED = ('institutional-host-no-checksum', 'third-party-host-no-checksum', 'mutable-no-checksum',
                'checksum-published-not-recomputed', 'verification-failed')
INTEGRITY_CATEGORY = {'institutional-host-no-checksum': 'missing checksum',
                      'third-party-host-no-checksum': 'missing checksum',
                      'mutable-no-checksum': 'missing checksum',
                      'checksum-published-not-recomputed': 'checksum not recomputed',
                      'verification-failed': 'failed verification'}
RE = {"quantityKind": "qk:ReynoldsNumber", "unit": "UNITLESS"}


def path(r, p):
    for k in p.split('.'):
        if not isinstance(r, dict):
            return None
        r = r.get(k)
    return r


def eq(k, v):
    return {'eq': [k, v]}


def version_of(rec):
    v = rec.get('eng:versionLifecycle', {})
    return v.get('eng:version') or v.get('eng:status') or 'unknown'


def stale_copies(projected, current):
    """Copied properties whose source record changed version since the copy."""
    idx = {r['@id']: r for r in current}
    return [(r['@id'], c['eng:property']) for r in projected for c in r.get('eng:denormalizedFrom', [])
            if c['eng:source'] not in idx or version_of(idx[c['eng:source']]) != c['eng:sourceVersion']]


def _envelope_rep(param):
    rep = {'form': 'envelope', 'status': param.get('eng:status')}
    if 'eng:min' in param:
        rep.update(min=param['eng:min'], max=param['eng:max'])
    if param.get('eng:reason'):
        rep['reason'] = param['eng:reason']
    return [rep]


def _meta(param):
    return {'quantityKind': param.get('eng:quantityKind'), 'unit': param.get('eng:unit')}


def regime_evidence(model, idx):
    """Regime evaluations of validation records that target `model`."""
    runs = [r for r in idx.values() if any(e['eng:role'] == 'validation-target' and e['eng:target'] == model['@id']
                                          for e in r.get('eng:relations', []))]
    out = []
    for run in runs:
        for v in idx.values():
            if v.get('eng:assetType') != 'validation-record':
                continue
            if not any(e['eng:role'] == 'generated-by' and e['eng:target'] == run['@id'] for e in v.get('eng:relations', [])):
                continue
            ev = v.get('eng:validationEvidence', {})
            for g in ev.get('eng:regimeEvaluations', []):
                out.append({'band': g['eng:band'], 'metric': ev.get('eng:metric', {}).get('eng:name'),
                            'n': g.get('eng:n'), 'sampleErrors': g.get('eng:sampleErrors'),
                            'threshold': g.get('eng:threshold'), 'fractionWithin': g.get('eng:fractionWithin'),
                            'source': v['@id'], 'sourceVersion': version_of(v)})
    return out


def project_records(records):
    from fcaprofile.logic import accuracy
    records = copy.deepcopy(records)
    idx = {r['@id']: r for r in records}
    fields = {'assetType': 'eng:assetType', 'nx': 'eng:numericalFidelity.eng:grid.eng:nx',
              'termsStatus': 'eng:accessAndTerms.eng:termsStatus', 'trainingUse': 'eng:accessAndTerms.eng:trainingUse',
              'lifecycle': 'eng:versionLifecycle.eng:status', 'identityStrength': 'eng:identity.eng:strength',
              'integrity': 'eng:integrity.eng:status', 'runIdentity': 'eng:evidence.eng:runIdentity',
              'reproducibility': 'eng:evidence.eng:reproducibility', 'evidenceKind': 'eng:evidence.eng:kind',
              'domainNamespace': 'eng:domainExtension.eng:namespace'}
    for r in records:
        for k, p in fields.items():
            v = path(r, p)
            if v is not None:
                r['eng:' + k] = v
        gen = [x for x in r.get('eng:relations', []) if x['eng:role'] == 'generated-by']
        # Provider-side denormalization: publish the recorded resolution of each
        # link.  Without a recorded link the property stays absent (unknown).
        for rel in gen:
            r['eng:generatingResolution'] = rel.get('eng:resolution')
            run = idx.get(rel['eng:target'])
            if run:
                for b in run.get('eng:relations', []):
                    if b['eng:role'] == 'evaluation-benchmark':
                        r['eng:benchmarkResolution'] = (b.get('eng:resolution') if b['eng:target'] in idx
                                                        or b.get('eng:resolution') == 'persistent' else 'unresolved')
                        r.setdefault('eng:denormalizedFrom', []).append(
                            {'eng:property': 'eng:benchmarkResolution', 'eng:source': run['@id'],
                             'eng:sourceVersion': version_of(run)})
        # A dimensionless group takes unit and quantity kind from the extension
        # that defines it (here: the turbulence extension of the JHTDB records).
        if r.get('eng:frictionReynoldsNumber') and r.get('eng:domainNamespace') == TURBULENCE:
            r['eng:frictionReynoldsNumberMeta'] = dict(RE)
        env = (r.get('eng:trainingEnvelope') or {})
        params = env.get('eng:parameters') or {}
        for key, out in (('eng:reynoldsNumber', 'eng:envelopeRe'), ('eng:frictionReynoldsNumber', 'eng:envelopeRetau')):
            if key in params:
                r[out] = _envelope_rep(params[key])
                r[out + 'Meta'] = _meta(params[key])
            elif env and r.get('eng:assetType') == 'trained-model' and env.get('eng:status') in ('partial', 'unknown'):
                pass   # the parameter stays unknown
        if r.get('eng:assetType') == 'trained-model':
            ev = regime_evidence(r, idx)
            if ev:
                r['eng:regimeEvidence'] = ev
                tv, why, frac = accuracy(ev, CQ7_BAND, REQUIREMENT['threshold'], REQUIREMENT['minFraction'],
                                         REQUIREMENT['metric'])
                if frac is not None:
                    r[ACC_PROP] = frac
                    r.setdefault('eng:denormalizedFrom', []).append(
                        {'eng:property': ACC_PROP, 'eng:source': ev[0]['source'],
                         'eng:sourceVersion': ev[0]['sourceVersion'],
                         'eng:derivation': 'empirical fraction of test samples with 30 <= Re <= 45 and relative '
                                           'L2 error <= 0.02, from the sample errors of the validation record'})
        if r.get('eng:integrity') in INTEGRITY_CATEGORY:
            r['eng:integrityCategory'] = INTEGRITY_CATEGORY[r['eng:integrity']]
    return records, fields


QUERIES = {
    'CQ1': {'question': 'Find channel-flow simulation datasets whose friction Reynolds number lies in or reaches '
                        '900-1100 and whose streamwise grid has at least 2048 points.',
            'predicate': {'and': [eq('eng:assetType', 'dataset'), eq('eng:dataOrigin', 'simulation'),
                                  {'overlaps': ['eng:frictionReynoldsNumber', [900, 1100]], **RE},
                                  {'gte': ['eng:nx', 2048]}]}},
    'CQ2': {'question': 'Find simulation datasets whose generation is at least reconstructable, and report '
                        'whether it is replayable.',
            'predicate': {'and': [eq('eng:assetType', 'dataset'), eq('eng:evidenceKind', 'simulation'),
                                  {'or': [eq('eng:reproducibility', 'reconstructable'),
                                          eq('eng:reproducibility', 'replayable')]}]},
            'report': 'eng:reproducibility'},
    'CQ3': {'question': 'Find datasets whose permission to train models is undetermined (neither granted nor '
                        'prohibited).',
            'predicate': {'and': [eq('eng:assetType', 'dataset'), eq('eng:trainingUse', 'undetermined')]},
            'report': 'eng:trainingUse'},
    'CQ4': {'question': 'Find turbulence models whose recorded training envelope covers Re_tau = 1000 '
                        '(training coverage only).',
            'predicate': {'and': [eq('eng:assetType', 'trained-model'), eq('eng:domainNamespace', TURBULENCE),
                                  {'envelope_covers': ['eng:envelopeRetau', [1000, 1000]], **RE}]}},
    'CQ5': {'question': 'Find benchmark results whose generating run and benchmark links are persistent.',
            'predicate': {'and': [eq('eng:assetType', 'benchmark-result'), eq('eng:benchmarkResolution', 'persistent'),
                                  eq('eng:generatingResolution', 'persistent')]}},
    'CQ6': {'question': 'Find legacy proxy records whose bytes are not verified: missing checksum, checksum '
                        'not recomputed or failed verification.',
            'predicate': {'and': [eq('eng:lifecycle', 'legacy-unversioned'), eq('eng:identityStrength', 'proxy'),
                                  {'or': [eq('eng:integrity', x) for x in NOT_VERIFIED]}]},
            'report': 'eng:integrityCategory'},
    'CQ7': {'question': 'Find Burgers surrogates whose recorded training envelope covers 30 <= Re <= 45 '
                        '(training-envelope discovery).',
            'predicate': {'and': [eq('eng:assetType', 'trained-model'), eq('eng:domainNamespace', PDE_SURROGATE),
                                  {'envelope_covers': ['eng:envelopeRe', CQ7_BAND], **RE}]}},
    'CQ8': {'question': 'Find Burgers surrogates whose recorded training envelope covers 30 <= Re <= 45 and whose '
                        'empirical validation evidence shows that at least 90 % of the test predictions in that '
                        'regime have relative error no greater than 2 % (illustrative requirement).',
            'predicate': {'and': [eq('eng:assetType', 'trained-model'), eq('eng:domainNamespace', PDE_SURROGATE),
                                  {'envelope_covers': ['eng:envelopeRe', CQ7_BAND], **RE},
                                  {'accuracy': {'band': CQ7_BAND, 'property': ACC_PROP, **REQUIREMENT}}]}},
}

# Expected open-world outcomes, written by the curator from the record fields
# before the evaluator ran (matches and indeterminate; everything else is a
# non-match).  check_queries compares them with the computed outcomes.
B = 'urn:fca:burgers:'
EXPECTED = {
    'CQ1': {'match': ['https://turbulence.idies.jhu.edu/datasets/wallBoundedTurbulence/channelFlow'], 'indeterminate': []},
    'CQ2': {'match': ['https://github.com/ISosnovik/top'] + [B + f'dataset:{n}' for n in
                                                             ('solver-output', 'test', 'train-a', 'train-b')],
            'indeterminate': []},
    'CQ3': {'match': ['https://doi.org/10.5281/zenodo.15174157', 'https://github.com/ISosnovik/top',
                      'urn:fca:realvibrations:rv-000145', 'urn:fca:wh:dataset'], 'indeterminate': []},
    'CQ4': {'match': [], 'indeterminate': []},
    'CQ5': {'match': [], 'indeterminate': []},
    'CQ6': {'match': ['urn:fca:wh:dataset', 'https://github.com/ISosnovik/top',
                      'https://turbulence.idies.jhu.edu/datasets/wallBoundedTurbulence/channelFlow',
                      'https://turbulence.pha.jhu.edu/Channel5200.aspx', 'urn:fca:esm:IT-2012-0008:IT.NVL..HNE:ACC:MP'],
            'indeterminate': ['urn:fca:realvibrations:rv-000145']},
    'CQ7': {'match': [B + 'model:v2'], 'indeterminate': []},
    'CQ8': {'match': [], 'indeterminate': []},
}


def main():
    records, fields = project_records(R.load_records(ROOT / 'outputs/step05/canonical_records'))
    qs = {k: v['predicate'] for k, v in QUERIES.items()}
    props = {'eng:' + x: '_eng_' + x.lower() for x in (*fields, 'benchmarkResolution', 'generatingResolution')}
    props.update({'eng:envelopeRe': '_eng_envre', 'eng:envelopeRetau': '_eng_envretau',
                  ACC_PROP: '_eng_acc_re_30_45_rl2_0p02'})
    R.save_records(records, ROOT / 'outputs/step06/candidate_records')
    original = json.loads((ROOT.parent / 'manuscript/competency_queries.json').read_text())
    spec = {'querySet': QUERY_SET, 'interfaceVersion': V.INTERFACE_VERSION, 'profileVersion': V.PROFILE_VERSION,
            'properties': props, 'queries': qs,
            'questions': {k: v['question'] for k, v in QUERIES.items()},
            'report': {k: v['report'] for k, v in QUERIES.items() if 'report' in v},
            'expected_open_world': EXPECTED, 'requirement_cq8': REQUIREMENT,
            'source_questions_v0_3': original['queries'], 'mapping_notes': __doc__,
            'history': 'CQ1-CQ6 were frozen in cq-v0.3 before the audited records were evaluated; cq-v0.6 '
                       'revises CQ1-CQ4 and CQ6 as stated in mapping_notes, keeps CQ5, and adds CQ7-CQ8.'}
    R.write_json(ROOT / 'outputs/step06/frozen_queries.json', spec)
    R.write_json(ROOT / f'competency_queries_{QUERY_SET}.json',
                 {k: spec[k] for k in ('querySet', 'interfaceVersion', 'profileVersion', 'questions', 'queries',
                                       'properties', 'report', 'expected_open_world', 'requirement_cq8', 'mapping_notes', 'history')})
    print('Competency questions:', len(qs), 'candidate records:', len(records))


if __name__ == '__main__':
    main()
