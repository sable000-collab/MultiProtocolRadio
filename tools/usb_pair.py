"""Odd-mode half of a differential pair over a ground plane. Finite volume model. All dimensions in micrometres."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def solve(w=170,g=250,h=99.4,dk=4.1,d=3,mask=3.8):
 def axis(a):
  return np.unique(np.concatenate([np.linspace(x,y,int(np.ceil((y-x)/step))+1) for x,y,step in zip(a,a[1:], [d]*(len(a)-2)+[18])]))
 a0=g/2; a1=a0+w; a2=a1+250
 x=axis([0,a0,a1,a2,a2+60,2400]);y=axis([-h,0,30.48,35,50.24,140,2000])
 X,Y=np.meshgrid(x,y);N=X.size;I=np.arange(N).reshape(X.shape)
 signal=(X>=a0)&(X<=a1)&(Y>=0)&(Y<=35)
 fixed=signal|(X==0)|((X>=a2)&(Y>=0)&(Y<=35))|(Y==-h)
 i=I[:-1,:-1].ravel();a,b=np.meshgrid(np.diff(x),np.diff(y));r=(a/b).ravel()
 xx,yy=np.meshgrid((x[:-1]+x[1:])/2,(y[:-1]+y[1:])/2)
 er=np.where(yy<0,dk,np.where((yy<30.48)|((((xx>a0)&(xx<a1))|(xx>a2))&(yy<50.24)),mask,1)).ravel()
 def cap(e):
  j=i+len(x);l=np.r_[i,j,i,i+1];u=np.r_[i+1,j+1,j,j+1];t=np.r_[e/r,e/r,e*r,e*r]*.5
  A=coo_matrix((np.r_[t,t,-t,-t],(np.r_[l,u,l,u],np.r_[l,u,u,l])),shape=(N,N)).tocsr()
  f=~fixed.ravel();v=signal.ravel().astype(float);v[f]=spsolve(A[f][:,f],-(A@v)[f]);return (v@(A@v))
 return 2*376.7303137/np.sqrt(cap(er)*cap(1))

if __name__ == "__main__":
 print("Nominal straight pair, lateral ground 250 um, no pad or transition model")
 for w in (160,170,180):
  print(f"{w} um width, {420-w} um gap, {solve(w,420-w):.2f} ohm differential")
