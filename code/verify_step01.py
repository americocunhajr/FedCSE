"""Replay every saved real-data model and check its metric and predictions."""
from pathlib import Path
import json
import numpy as np
from fcaprofile import records as R
from step01_wh_trained_model import load_benchmark, free_run_rmse, LOADER_TEST

base = Path(__file__).resolve().parent
out = base / 'outputs/step01'
metrics = json.loads((out / 'metrics.json').read_text())
assert metrics['isSyntheticDemo'] is False
data = load_benchmark('loader', data_dir=str(base / 'data/loader_cache'))
assert data['sha256'] == metrics['data_sha256']
rows = []
for prefix, details in metrics['details'].items():
    for method in ('subspace', 'output_error'):
        entry = details[method]
        path = out / entry['model_file']
        assert R.sha256_file(path) == entry['sha256']
        model = np.load(path)
        u = data['u'][slice(*LOADER_TEST)] - model['mu_u']
        y = data['y'][slice(*LOADER_TEST)] - model['mu_y']
        score, prediction, initial_state = free_run_rmse(*(model[k] for k in ('A','B','C','D')), u, y)
        np.testing.assert_allclose(score*1000, entry['rmse_mV'], rtol=1e-12)
        np.testing.assert_allclose(prediction + model['mu_y'], model['y_hat_test'], atol=1e-12)
        rows.append({'prefix': prefix, 'method': method, 'replayed_rmse_mV': score*1000,
                     'prediction_max_abs_difference_V': float(np.max(abs(prediction + model['mu_y'] - model['y_hat_test'])))})
records = R.load_records(out / 'records')
# These records are the raw output of step 1.  The migration step sets the
# profile version and the governance step completes the dataset's two-axis
# evidence; the canonical records are validated in full by validate_records.py.
COMPLETED_LATER = ('incorrect profile version', 'incorrect profile target',
                   'without run-identity and reproducibility evidence')
issues = [i for i in R.validate_records(records) if not i.endswith(COMPLETED_LATER)]
assert not issues, issues
R.write_json(out/'replay_checks.json', {'isSyntheticDemo': False, 'models': rows,
    'records_valid': True, 'record_count': len(records), 'data_sha256': data['sha256']})
print(json.dumps({'saved_model_replays':len(rows),'records_valid':True,'records':len(records)}))
