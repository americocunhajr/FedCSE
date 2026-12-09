"""Review gates: complete macro declarations and traceable field-record coverage.

Legacy prose is preserved without upgrading it to verified evidence. Structured
unknowns are valid; an absent mandatory aspect or unsupported 'supported' is not.
"""
from . import vocabulary as V

LEGACY = ('dataOrigin', 'system', 'domainOfDefinition',
          'discretizationOrSampling', 'forcing', 'quantities',
          'fidelityUncertainty', 'validityRegime', 'volumeFormat', 'intendedTasks')

def macro_schema():
    item = {'oneOf': [
        {'type': 'string', 'minLength': 1},
        {'type': 'object', 'required': ['status', 'value'], 'properties': {
            'status': {'enum': ['supported', 'partial', 'absent', 'unknown', 'not-assessed']},
            'evidence': {'type': 'string'}},
         'allOf': [{'if': {'properties': {'status': {'const': 'supported'}}},
                    'then': {'required': ['evidence'], 'properties': {
                        'evidence': {'type': 'string', 'minLength': 1},
                        'value': {'not': {'type': 'null'}}}}}]}
    ]}
    aliases = list(zip(V.MACRO_ASPECTS, ('eng:'+k for k in LEGACY)))
    return {'type': 'object', 'allOf': [
        {'oneOf': [{'required': [a]}, {'required': [b]}]} for a,b in aliases],
        'properties': {k: item for pair in aliases for k in pair}}

def field_coverage(record, row):
    """Raise on stale field-readiness counts or unsupported evidence upgrades."""
    macro = record['eng:macro']
    counts = {s: sum(macro[k]['status'] == s for k in V.MACRO_ASPECTS)
              for s in ('supported', 'partial')}
    for k in V.MACRO_ASPECTS:
        cell = macro[k]
        if cell['status'] == 'supported' and (
                not str(cell.get('evidence', '')).strip() or cell.get('value') is None):
            raise ValueError(f"{record['@id']}: {k} lacks supporting evidence/value")
    for s,count in counts.items():
        if row['macro_coverage'][s] != count:
            raise ValueError(f"{record['@id']}: readiness {s} is stale: "
                             f"{row['macro_coverage'][s]} != {count}")
    return {'record': record['@id'], **counts, 'total': len(V.MACRO_ASPECTS),
            'evidence_pointers_present': True}
