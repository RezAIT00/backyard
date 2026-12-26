"""sheet_stand.py: picture MILL_stand (.73 mm a point) for the farm stand. v in metres, row 0 = LOWER edge of a board (letters are therefore drawn upside down here)
0..28 board under the roof, 2.60 long | .29..89 four boards of the front, .15 each, letters run over the upper two | .90..1.23 plain backs and edges | 1.24..1.335 paper and paint for small things: box text u 0...36, jar labels u .40 + .07k (5), flat colours u .80 + .05k: brown egg, white egg, pulp, lid gold, twine, wax red, honey, dark tin, cream paper"""
from paintlib import *; from PIL import ImageDraw,ImageFont; import paintlib as L
FT=R+"assets/fonts/"; GREEN=np.array([.022,.060,.036]); RED=np.array([.230,.035,.022]); INKB=np.array([.03,.03,.035])
def words(h,w,items,seed,wob=1.0):
    """hand-painted letters: every letter a little off, edges trembling. items = (text, font, letter height m, x middle m, y middle m, colour)"""
    q=np.random.default_rng(seed); out=np.zeros((h,w,4),np.float32)
    for t,f,sz,cx,cy,col in items:
        F=ImageFont.truetype(FT+f,int(sz/PX*1.38)); im=Image.new("L",(w,h),0); wd=sum(F.getlength(c)+sz/PX*.05 for c in t); x=cx/PX-wd/2
        for c in t:
            g=Image.new("L",(int(sz/PX*2.4),int(sz/PX*2.6)),0); d=ImageDraw.Draw(g); d.text((g.width/2,g.height/2),c,font=F,fill=255,anchor="mm"); g=g.rotate(q.normal()*1.6,resample=Image.BICUBIC); im.paste(255,(int(x+F.getlength(c)/2-g.width/2),int(h-cy/PX-g.height/2+q.normal()*sz/PX*.018)),g); x+=F.getlength(c)+sz/PX*.05
        a=np.asarray(im,np.float32)/255; dy,dx=[gf(q.normal(size=(h,w)),7)*7*3.5*wob for _ in(0,1)]; yy,xx=np.mgrid[0:h,0:w]; a=mc(a,[yy+dy,xx+dx],order=1); a=ss(.35,.65,gf(a,.8)); out[...,:3]=np.where(a[...,None]>out[...,3:],col,out[...,:3]); out[...,3]=np.maximum(out[...,3],a)
    return out[::-1].copy()
w=I(2.6); h=I(.28); k=words(h,w,[("FARM STAND","LondrinaSolid-Black.ttf",.165,1.30,.150,GREEN)],1); yy=np.arange(h)[:,None]*PX; xx=np.arange(w)[None]*PX; ln=((abs(yy-.026)<.0045+.0008*np.sin(xx*9))|(abs(yy-.257)<.0045+.0008*np.sin(xx*7+2)))&(xx>.05)&(xx<2.55); k[...,:3]=np.where((k[...,3]<.5)[...,None],GREEN,k[...,:3]); k[...,3]=np.maximum(k[...,3],ln*.95); face(0,0,h,w,-.15,ink=k,top=.6,nails=[(.03,.07),(.03,.21),(2.57,.07),(2.57,.21),(1.3,.05),(1.3,.23)])
hh=I(.15); k=words(4*hh,w,[("EGGS","LondrinaSolid-Regular.ttf",.185,.44,.445,RED),("HONEY","LondrinaSolid-Regular.ttf",.185,1.21,.445,RED),("APPLES","LondrinaSolid-Regular.ttf",.185,2.10,.445,RED)],2)
for i in range(4): face(I(.29)+i*hh,0,hh,w,[.5,.25,.05,.0][i],ink=k[::1][i*hh:(i+1)*hh],top=.35,nails=[(a,b) for a in(.045,2.555) for b in(.035,.115)])
face(I(.90),0,I(.33),w,.35)
y=I(1.24); hs=I(.095); B[I(1.235):I(1.345)]=.02; r2=np.random.default_rng(5)
face(y,0,hs,I(.36),-.3,ink=words(hs,I(.36),[("PAY HERE","LondrinaSolid-Regular.ttf",.036,.18,.064,INKB),("THANK YOU","LondrinaSolid-Light.ttf",.024,.18,.024,INKB)],3,.6))
for i in range(5):
    x=I(.40+.07*i); a=I(.062); hb=I(.04); pap=np.array([.62,.55,.40])*(1+.03*nz((hb,a),.01,.01)[...,None]); t=words(hb,a,[("HONEY","Kalam-Bold.ttf",.0095,.031,.0255,np.array([.12,.05,.02])),(["clover","apple","linden","clover","wild"][i],"Kalam-Regular.ttf",.0075,.031,.0125,INKB)],10+i,.12); B[y:y+hb,x:x+a]=mix(pap,t[...,:3],t[...,3:]*.9); O[y:y+hb,x:x+a]=.8; N[y:y+hb,x:x+a]=0
C=[(.42,.235,.135),(.68,.60,.50),(.30,.285,.26),(.60,.42,.14),(.36,.25,.13),(.20,.024,.016),(.52,.20,.018),(.10,.10,.10),(.60,.55,.44),(.013,.019,.010)]; RO=[.45,.45,.95,.32,.95,.4,.12,.45,.85,.05]; ME=[0,0,0,1,0,0,0,1,0,0]
for i,(c,ro,me) in enumerate(zip(C,RO,ME)):
    x=I(.80+.05*i); a=I(.045); sh=(hs,a); m=.05*nz(sh,.006,.006)+.05*nz(sh,.0012,.0012); sp=ss(2.0,2.6,nz(sh,.0011,.0011)) if i==0 else 0; B[y:y+hs,x:x+a]=np.array(c)*(1+m*(1.6 if i in(2,4) else .7))[...,None]*(1-.35*np.asarray(sp)[...,None] if i==0 else 1); O[y:y+hs,x:x+a]=ro; L.M_[y:y+hs,x:x+a]=me; g=gf(nz(sh,.0012,.0012),1)*(.35 if i in(2,4) else .02); N[y:y+hs,x:x+a]=np.stack(np.gradient(g)[::-1],-1)
x=I(.80+.05*6); a=I(.045); L.R_[y:y+hs,x:x+a]=.55; B[y:y+hs,x:x+a]*=.45
save("MILL_stand",sys.argv[1]); Image.fromarray((srgb(B)*255).clip(0,255).astype(np.uint8)).crop((0,0,2000,1230)).transpose(Image.FLIP_TOP_BOTTOM).save(sys.argv[1].replace(".jpg","_z.jpg"),quality=88)
