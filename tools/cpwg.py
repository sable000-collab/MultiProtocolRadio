"""Symmetric electrostatic finite volume model. All dimensions in micrometres."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def solve(w,g=200,h=99.4,dk=4.1,d=3,mask=3.8):
 def axis(a):
  return np.unique(np.concatenate([np.linspace(x,y,int(np.ceil((y-x)/step))+1) for x,y,step in zip(a,a[1:], [d]*(len(a)-2)+[18])]))
 x=axis([0,w/2,w/2+g,w/2+g+60,2000]);y=axis([-h,0,30.48,35,50.24,140,2000])
 X,Y=np.meshgrid(x,y);N=X.size;I=np.arange(N).reshape(X.shape)
 signal=(X<=w/2)&(Y>=0)&(Y<=35)
 fixed=signal|((X>=w/2+g)&(Y>=0)&(Y<=35))|(Y==-h)
 i=I[:-1,:-1].ravel();a,b=np.meshgrid(np.diff(x),np.diff(y));r=(a/b).ravel()
 xx,yy=np.meshgrid((x[:-1]+x[1:])/2,(y[:-1]+y[1:])/2)
 er=np.where(yy<0,dk,np.where((yy<30.48)|(((xx<w/2)|(xx>w/2+g))&(yy<50.24)),mask,1)).ravel()
 def cap(e):
  j=i+len(x);l=np.r_[i,j,i,i+1];u=np.r_[i+1,j+1,j,j+1];t=np.r_[e/r,e/r,e*r,e*r]*.5
  A=coo_matrix((np.r_[t,t,-t,-t],(np.r_[l,u,l,u],np.r_[l,u,u,l])),shape=(N,N)).tocsr()
  f=~fixed.ravel();v=signal.ravel().astype(float);v[f]=spsolve(A[f][:,f],-(A@v)[f]);return 2*(v@(A@v))
 return 376.7303137/np.sqrt(cap(er)*cap(1))
if __name__=='__main__':
 print('width gap height Dk mesh mask Z_ohm')
 for w in [140,150,160,165,170,175,180,190,200]:print(w,200,99.4,4.1,3,3.8,round(solve(w),3))
