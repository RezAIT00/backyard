"""one more mesh at the end of an export .bin (corner arrays, film metres)"""
import numpy as np; F=np.array([.01,-.01,.01])
def wr(f,m,P,T,N,U,C,S):
    f.seek(0,2); m["off"]=f.tell(); m["nv"],m["nt"]=len(P),len(T); lo,hi=P.min(0),P.max(0); at=(lo+hi)/2; m["at"]=(at/F).tolist(); m["size"]=(hi-lo).tolist(); w=lambda a,t=np.float32:f.write(np.ascontiguousarray(a,dtype=t).tobytes()); w((P-at)/F); w(T,np.int32); w(N*[1,-1,1]); w(U); w(C); w(S,np.int32)
