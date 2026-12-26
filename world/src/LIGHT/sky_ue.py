"""Film sky.exr -> Unreal textures.   cd unreal/tools; ./bl.sh - ../../world/src/LIGHT/sky_ue.py      (writes assets/light)
 T_sky.exr       8192x2048 half, u = 0.5 - yaw/360 (yaw left of film +Y), v from the top = (90-el)/92, el 90..-2: the visible sky
 T_skycube.hdr   4096x2048 whole sphere, same u, v = (90-el)/180, ground colour below the horizon as in the film's world shader: the sky light
Unreal's long-lat lookup is u = .5 + atan2(X,-Y)/2pi in Unreal axes (X = film X, Y = -film Y), which is the film's u. No turning needed."""
import OpenImageIO as oiio, numpy as np, os
R="C:/Backyard/"; O=R+"assets/light/"; os.makedirs(O,exist_ok=True); PAD=4
A=oiio.ImageBuf(R+"scene/backyard-pov-scene/assets/light/sky.exr").get_pixels(oiio.FLOAT)[PAD:,:,:3]; H,W=A.shape[:2]
def size(a,w,h): return oiio.ImageBufAlgo.resize(oiio.ImageBuf(np.ascontiguousarray(a.astype(np.float32))),"",0,oiio.ROI(0,w,0,h,0,1,0,3)).get_pixels(oiio.FLOAT)
def save(a,f,t):
    sp=oiio.ImageSpec(a.shape[1],a.shape[0],3,t); 
    if t=="half": sp.attribute("compression","zip")
    o=oiio.ImageOutput.create(f); assert o.open(f,sp),o.geterror(); assert o.write_image(np.ascontiguousarray(np.clip(a,0,60000).astype(np.float32))),o.geterror(); o.close(); print("saved",f,a.shape,a.max())
save(size(A,W,2048),O+"T_sky.exr","half")
cw,ch=4096,2048; B=size(A,cw,1046); el=90-(np.arange(ch)+.5)/ch*180; v=(90-el)/92*1046-.5; y0=np.clip(np.floor(v).astype(int),0,1044); f=np.clip(v-y0,0,1)[:,None,None]
C=B[y0]*(1-f)+B[y0+1]*f; k=np.clip((np.radians(-.3)-np.sin(np.radians(el)))/.03,0,1)[:,None,None]; C=C*(1-k)+np.float32([1.1,1.05,.75])*k; save(C,O+"T_skycube.hdr","float")
