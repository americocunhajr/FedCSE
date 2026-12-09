#!/usr/bin/env python3
"""Fetch the exact published JHTDB 800-point friction Reynolds number time series.
Run with Internet access, then re-run draw_figures.py. This script NEVER simulates missing points.
Original source: https://turbulence.pha.jhu.edu/docs/channel/re-tau.txt
Credit: JHTDB, ODC-By 1.0, https://turbulence.pha.jhu.edu/citing.aspx
"""
from pathlib import Path
import urllib.request, io
import numpy as np
url='https://turbulence.pha.jhu.edu/docs/channel/re-tau.txt'
out=Path(__file__).parent/'jhtdb_re_tau_full.txt'
request=urllib.request.Request(url,headers={'User-Agent':'DCE-reproducibility/1.0'})
with urllib.request.urlopen(request,timeout=30) as r:
 raw=r.read().decode('utf-8')
dat=np.loadtxt(io.StringIO(raw),skiprows=2)
if dat.shape!=(800,2):raise ValueError(f'Expected 800 x 2 observations, found {dat.shape}')
assert abs(dat[0,0]-.0325)<.0001 and abs(dat[-1,0]-26)<.0001
np.savetxt(out,dat,fmt='%.8f',header='JHTDB channel flow time  Re_tau\nPublished source https://turbulence.pha.jhu.edu/docs/channel/re-tau.txt',comments='# ')
print('Saved',out,'n=800, min=',dat[:,1].min(),'max=',dat[:,1].max())
