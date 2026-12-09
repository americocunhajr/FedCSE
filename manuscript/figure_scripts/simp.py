"""40x40 cantilever topology optimization, educational implementation of SIMP/OC/FE.
Deterministic run, unrelated to TOP dataset. Uses standard Q4/SIMP/optimality-criteria operations; the source is bundled. This is an illustrative cantilever, not the TOP generator or its deposited run."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as la
from scipy.ndimage import convolve
from pathlib import Path

def optimize(nelx=40,nely=40,iters=100,return_log=False):
 E0,Emin,nu=1.0,1e-9,.3;penal=3.;volfrac=.5;rmin=1.5
 k=np.array([.5-nu/6,.125+nu/8,-.25-nu/12,-.125+3*nu/8,-.25+nu/12,-.125-nu/8,nu/6,.125-3*nu/8])
 KE=E0/(1-nu**2)* (np.array([[k[0],k[1],k[2],k[3],k[4],k[5],k[6],k[7]],
 [k[1],k[0],k[7],k[6],k[5],k[4],k[3],k[2]],
 [k[2],k[7],k[0],k[5],k[6],k[3],k[4],k[1]],
 [k[3],k[6],k[5],k[0],k[7],k[2],k[1],k[4]],
 [k[4],k[5],k[6],k[7],k[0],k[1],k[2],k[3]],
 [k[5],k[4],k[3],k[2],k[1],k[0],k[7],k[6]],
 [k[6],k[3],k[4],k[1],k[2],k[7],k[0],k[5]],
 [k[7],k[2],k[1],k[4],k[3],k[6],k[5],k[0]]]))
 edofMat=np.zeros((nelx*nely,8),dtype=np.int32)
 for elx in range(nelx):
  for ely in range(nely):
   el=elx*nely+ely;n1=(nely+1)*elx+ely;n2=(nely+1)*(elx+1)+ely
   edofMat[el]=[2*n1+2,2*n1+3,2*n2+2,2*n2+3,2*n2,2*n2+1,2*n1,2*n1+1]
 iK=np.kron(edofMat,np.ones((8,1))).flatten().astype(int);jK=np.kron(edofMat,np.ones((1,8))).flatten().astype(int)
 ndof=2*(nelx+1)*(nely+1);F=np.zeros(ndof);U=np.zeros(ndof)
 # Downward load at right edge midpoint; left fixed
 F[2*((nelx)*(nely+1)+nely//2)+1]=-1
 fix=np.arange(2*(nely+1));free=np.setdiff1d(np.arange(ndof),fix)
 # Construct sparse cone filter from geometric neighborhood
 rr=int(np.ceil(rmin));Hi=[];Hj=[];Hv=[]
 for i in range(nelx):
  for j in range(nely):
   a=i*nely+j
   for kx in range(max(0,i-rr+1),min(nelx,i+rr)):
    for ky in range(max(0,j-rr+1),min(nely,j+rr)):
     v=rmin-np.hypot(i-kx,j-ky)
     if v>0:Hi.append(a);Hj.append(kx*nely+ky);Hv.append(v)
 H=sp.coo_matrix((Hv,(Hi,Hj)),shape=(nelx*nely,nelx*nely)).tocsr();Hs=np.asarray(H.sum(axis=1)).ravel()
 x=np.ones(nely*nelx)*volfrac;states={};log=[]
 for it in range(1,iters+1):
  sK=((Emin+x**penal*(E0-Emin))[:,None]*KE.flatten()[None,:]).ravel()
  K=sp.coo_matrix((sK,(iK,jK)),shape=(ndof,ndof)).tocsc();K=(K+K.T)*.5
  U[free]=la.spsolve(K[free,:][:,free],F[free]);ce=np.sum((U[edofMat]@KE)*U[edofMat],axis=1)
  dc=-penal*x**(penal-1)*(E0-Emin)*ce
  dc=np.asarray(H@(x*dc)/(Hs*np.maximum(.001,x))).ravel()
  lo,hi=0,1e9
  while (hi-lo)/(hi+lo)>1e-3:
   mid=(hi+lo)/2
   xn=np.maximum(.001,np.maximum(x-.2,np.minimum(1,np.minimum(x+.2,x*np.sqrt(np.maximum(0,-dc/mid))))))
   if xn.mean()>volfrac:lo=mid
   else:hi=mid
  residual=float(np.linalg.norm((K@U-F)[free])/np.linalg.norm(F[free]))
  log.append(dict(iteration=it,complianceBeforeUpdate=float(F@U),relativeFreeDOFResidual=residual,volumeAfterUpdate=float(xn.mean()),maximumDesignChange=float(np.max(np.abs(xn-x)))))
  x=xn
  if it in [1,10,30,100]:states[it]=x.reshape(nelx,nely).T[::-1,:].copy()
 return (states,log) if return_log else states
if __name__=='__main__':
 states=optimize();np.savez_compressed(Path(__file__).parent/'simp40x40_states.npz',**{f'iter{i}':v for i,v in states.items()});print({i: (float(v.min()),float(v.max()),float(v.mean())) for i,v in states.items()})
