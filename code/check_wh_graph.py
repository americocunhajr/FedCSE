#!/usr/bin/env python3
"""Check the benchmark graph against real file bytes and independent simulation.

This validates the open run. The published MATLAB result remains a citation,
not a computationally reproduced run. No identifier registration is inferred.
"""
import json
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from scipy import signal
from fcaprofile import records as R

ROOT=Path(__file__).resolve().parent
PREFIX='urn:fca:wh:'

def check(records, root=ROOT):
    idx={r['@id']:r for r in records}
    get=lambda name: idx[PREFIX+name]
    out=root/'outputs/step01'
    metrics=json.loads((out/'metrics.json').read_text())
    if metrics['isSyntheticDemo']:raise ValueError('Synthetic metrics forbidden')
    dataset=get('dataset');model=get('trained-model');env=get('environment')
    result=get('benchmark-result');definition=get('benchmark-definition')
    if dataset.get('eng:isSyntheticDemo') is not False or result.get('eng:isSyntheticDemo') is not False:
        raise ValueError('Open benchmark records must explicitly declare real data')
    source=root/'data/loader_cache/WienerHammerBenchMark/WienerHammerBenchMark.mat'
    def require(condition, message):
        if not condition:raise ValueError(message)
    require(R.sha256_file(source)==dataset['eng:sha256']==metrics['data_sha256'],
            'Dataset checksum does not match source bytes')
    require(R.sha256_file(root/'step01_wh_trained_model.py')==env['eng:scriptSha256'],
            'Execution script checksum does not match recorded environment')
    require(env['eng:software']==metrics['environment'],'Execution environment mismatch')
    parameter=(out/model['eng:parameterFile']).resolve()
    require(parameter.parent==out.resolve(),'Parameter file escapes artifact directory')
    require(R.sha256_file(parameter)==model['eng:parameterSha256'],'Model checksum mismatch')
    entry=metrics['details']['loader_prefix']['output_error']
    selected=out/entry['model_file']
    require(R.sha256_file(selected)==entry['sha256'],'Detailed model checksum mismatch')
    with np.load(parameter,allow_pickle=False) as primary,np.load(selected,allow_pickle=False) as detail:
        for key in ('A','B','C','D','mu_u','mu_y','Ts'):
            require(np.array_equal(primary[key],detail[key]),f'Model alias mismatch: {key}')
        mat=loadmat(source)
        u=mat['uBenchMark'].ravel();y=mat['yBenchMark'].ravel()
        ts=1/float(mat['fs'].item())
        require(float(primary['Ts'])==ts==dataset['eng:samplingTime_s'],'Sampling time mismatch')
        split=definition['eng:split'];train=split['estimation'];test=split['test']
        require(train==[5200,105200] and test==[105200,184000],
                'Benchmark split differs from verified loader contract')
        require(get('run:training')['eng:estimationSlice']==train,'Training slice mismatch')
        ut=u[slice(*test)]-primary['mu_u']
        # Independent SciPy state-space recurrence, using the stored initial state.
        _, simulated,_=signal.dlsim((primary['A'],primary['B'],primary['C'],primary['D'],ts),
                                   ut,x0=detail['x0_test'])
        prediction=simulated.ravel()+primary['mu_y']
        np.testing.assert_allclose(prediction,detail['y_hat_test'],rtol=1e-10,atol=1e-11)
        scored=len(prediction)-50
        score=float(np.sqrt(np.mean((prediction[50:]-y[slice(*test)][50:])**2))*1000)
        np.testing.assert_allclose(score,entry['rmse_mV'],rtol=1e-10)
        require(result['eng:unit']=='unit:MilliV','Result unit mismatch')
        require(result['eng:value']==round(score,1),'Result differs from recorded 0.1 mV rounding')
        require(metrics['scored_test_samples']==scored,'Scored sample count mismatch')
    # v0.8: the step-1 validity domain is stored as a training-input envelope;
    # its original (legacy) form is kept for this check.
    domain=model.get('eng:validityDomain') or model['eng:trainingEnvelope']['eng:legacy'];training=u[slice(*train)]
    env=model.get('eng:trainingEnvelope')
    if env:
        amp=env['eng:parameters']['eng:inputAmplitude']
        require(amp['eng:min']==float(training.min()) and amp['eng:max']==float(training.max()),
                'Training-input envelope mismatch')
    amplitude=domain['input_amplitude']
    require(amplitude['lower']==float(training.min()) and amplitude['upper']==float(training.max()),
            'Training amplitude domain mismatch')
    require(amplitude['unit']=='unit:V','Amplitude unit mismatch')
    np.testing.assert_allclose(domain['input_rms']['value'],np.sqrt(np.mean(training**2)),rtol=1e-12)
    require(domain['input_rms']['unit']=='unit:V','RMS unit mismatch')
    require(domain['sampling_time']['value']==ts and domain['sampling_time']['unit']=='unit:SEC',
            'Validity-domain sampling time mismatch')
    frequency,power=signal.welch(training,fs=1/ts,nperseg=8192)
    cumulative=np.cumsum(power)/power.sum()
    band=frequency[np.searchsorted(cumulative,[0.005,0.995])]
    require(np.array_equal(band,[domain['input_band']['lower'],domain['input_band']['upper']]),
            'Training power band mismatch')
    require(domain['input_band']['unit']=='unit:HZ','Frequency unit mismatch')
    inside=float(np.mean((u[slice(*test)]>=training.min()) & (u[slice(*test)]<=training.max())))
    require(inside==model['eng:testInputInsideTrainingAmplitude'],'Test coverage mismatch')
    expected=[('trained-model','generated-by','run:training'),
        ('run:training','training-data','dataset'),
        ('run:training','execution-environment','environment'),
        ('benchmark-result','generated-by','run:evaluation'),
        ('run:evaluation','input','trained-model'),('run:evaluation','input','dataset'),
        ('run:evaluation','evaluation-benchmark','benchmark-definition'),
        ('run:evaluation','execution-environment','environment')]
    for start,role,end in expected:
        require(any(e['eng:role']==role and e['eng:target']==PREFIX+end
                    and e['eng:resolution']=='local' for e in get(start)['eng:relations']),
                f'Open lineage link missing or misclassified: {start} / {role} / {end}')
    return {'isSyntheticDemo':False,'all_verified':True,'open_edges_checked':len(expected),
            'independent_simulator':'scipy.signal.dlsim; saved initial state',
            'rmse_mV':score,'scored_samples':scored,'reported_value_mV':result['eng:value'],
            'reported_rounding_mV':0.1,'test_inside_fraction':inside,
            'data_sha256':R.sha256_file(source),'model_sha256':R.sha256_file(parameter),
            'script_sha256':R.sha256_file(root/'step01_wh_trained_model.py'),
            'published_baseline_reproduced':False,
            'scope':'Open model file, source data, recorded environment, graph, validity and score; no PID registration'}

def main():
    report=check(R.load_records(ROOT/'outputs/step05/canonical_records'))
    R.write_json(ROOT/'outputs/step01/graph_checks.json',report)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
