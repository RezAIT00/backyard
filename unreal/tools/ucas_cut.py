"""ucas_cut.py IN/Backyard-Windows OUTFOLDER [first GB] [part GB] [write]    GAME: cuts a finished Unreal container (.ucas + .utoc, not signed, not encrypted) into partitions WITHOUT cooking or packing again.
A container is data blocks one after another, the .utoc says where each block lies (40 bit offset). With partitions: file number = offset / PartitionSize, place in it = offset % PartitionSize (IoStore.cpp, FileIoDispatcherBackend.cpp). The engine reads a chunk in one go, so a chunk must lie wholly in one partition: we cut only between chunks. Every part is a plain slice of the old file; the slice begins at a multiple of 64 KB, so memory mapped data keeps its alignment. In the .utoc only PartitionCount, PartitionSize and the 5 offset bytes of each block change.
Without "write": only plans and checks. With it: writes, then reads everything back and compares the SHA256 of each slice with the old file"""
import sys, os, struct, hashlib, json, time
import numpy as np
src, out = sys.argv[1], sys.argv[2]; nums=[a for a in sys.argv[3:] if a!='write']; first=float(nums[0])*1e9 if nums else 1.6e9; part=float(nums[1])*1e9 if len(nums)>1 else 1.85e9; do='write' in sys.argv; A=65536
t=bytearray(open(src+'.utoc','rb').read()); assert t[:16]==b'-==--==--==--==-', 'no table'
ver=t[16]; hs,ne,nb,bs,nm,ml,cb,di,pc=struct.unpack_from('<9I',t,20); fl=t[80]; seeds,=struct.unpack_from('<I',t,84); ps,=struct.unpack_from('<Q',t,88); wo,=struct.unpack_from('<I',t,96)
print(f'version {ver}, {ne} chunks, {nb} blocks of at most {cb} bytes, flags {fl} (1 compressed 2 encrypted 4 signed 8 indexed), partitions {pc}'); assert hs==144 and bs==12 and pc==1 and not fl&6
o=hs+12*ne; ol=np.frombuffer(t,np.uint8,10*ne,o).reshape(-1,10).astype(np.uint64); be=lambda a:sum(a[:,i]<<np.uint64(8*(4-i)) for i in range(5)); co,cl=be(ol[:,:5]).astype(np.int64),be(ol[:,5:]).astype(np.int64); o+=10*ne+4*seeds+4*wo
raw=np.frombuffer(t,np.uint8,12*nb,o).reshape(-1,12).astype(np.int64); bo=sum(raw[:,i]<<(8*i) for i in range(5)); sz=raw[:,5]|raw[:,6]<<8|raw[:,7]<<16; end=bo+((sz+15)&~15); size=os.path.getsize(src+'.ucas'); print(f'container {size:,} bytes, last block ends {end.max():,}'); assert end.max()<=size+15 and (np.diff(bo)>=0).all() or print('blocks are not in order of place, sorting')
f=co//cb; l=np.maximum(f,(co+cl-1)//cb); keep=cl>0; cs=np.minimum.reduceat if 0 else None      # first and last block of every chunk
C=sorted({(int(bo[a]),int(end[b])) for a,b in zip(f[keep],l[keep])}); C2=[]
for a,b in C:      # chunks that share blocks belong together
    if C2 and a<C2[-1][1]: C2[-1][1]=max(C2[-1][1],b)
    else: C2.append([a,b])
print(len(C2),'pieces that must stay whole, the biggest',f'{max(b-a for a,b in C2):,}'); covered=np.zeros(nb,bool)
for a,b in zip(f[keep],l[keep]): covered[a:b+1]=True
print('blocks that belong to no chunk:',int((~covered).sum()))
P=[]; a0=0; lim=first
for i,(a,b) in enumerate(C2):
    if b-a0>lim: P.append((a0,C2[i-1][1])); a0=a//A*A; lim=part
P.append((a0,min(size,(C2[-1][1])))); PS=(int(max(max(b-a for a,b in P)+A,first,part))+A-1)//A*A
new=np.empty(nb,np.int64); own=np.full(nb,-1)
for i,(a,b) in enumerate(P): m=(own<0)&(bo>=a)&(end<=(b if i<len(P)-1 else 1<<60)); own[m]=i; new[m]=bo[m]-a+i*PS
assert (own>=0).all(); assert ((new+sz-1*(sz>0))//PS==new//PS).all(); assert (new//PS==own).all(); assert new.max()<1<<40
assert (new//PS)[f[keep]].tolist()==(new//PS)[l[keep]].tolist(), 'a chunk lies in two parts'; assert ((new%PS-bo)%A==0).all()
for i,(a,b) in enumerate(P): print(f'  part {i}: {b-a:,} bytes from {a:,}')
print('partition size',f'{PS:,}','| sum',f'{sum(b-a for a,b in P):,}')
if not do: sys.exit()
os.makedirs(out,exist_ok=True); n=os.path.basename(src); t0=time.time(); H={}
with open(src+'.ucas','rb') as s:
    for i,(a,b) in enumerate(P):
        nme=f'{n}{f"_s{i}" if i else ""}.ucas'; s.seek(a); left=b-a; h=hashlib.sha256()
        with open(os.path.join(out,nme),'wb') as g:
            while left: q=s.read(min(left,1<<25)); assert q; g.write(q); h.update(q); left-=len(q)
        H[nme]=h.hexdigest()
for i in range(5): raw[:,i]=(new>>(8*i))&255
t[o:o+12*nb]=raw.astype(np.uint8).tobytes(); struct.pack_into('<I',t,52,len(P)); struct.pack_into('<Q',t,88,PS); open(os.path.join(out,n+'.utoc'),'wb').write(t)
for nme,h in H.items():
    g=hashlib.sha256()
    with open(os.path.join(out,nme),'rb') as s:
        while q:=s.read(1<<25): g.update(q)
    print('  read back',nme,'same' if g.hexdigest()==h else 'DIFFERENT'); assert g.hexdigest()==h
print(f'done in {time.time()-t0:.0f} s')
