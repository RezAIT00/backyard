"""sheet.py OUT PHOTO OURS PHOTO   one row photo | ours | photo, 540 px high like checks/SHOPS/cmp_produce.jpg. A picture may carry a crop in shares of its size: file.jpg@x0,y0,x1,y1"""
import sys; from PIL import Image
def op(a):
    f,_,c=a.partition("@"); im=Image.open(f).convert("RGB"); w,h=im.size
    if c: x=[float(v) for v in c.split(",")]; im=im.crop((int(x[0]*w),int(x[1]*h),int(x[2]*w),int(x[3]*h)))
    return im.resize((round(im.width*540/im.height),540),Image.LANCZOS)
I=[op(a) for a in sys.argv[2:]]; s=Image.new("RGB",(sum(i.width for i in I)+6*(len(I)-1),540)); x=0
for i in I: s.paste(i,(x,0)); x+=i.width+6
s.save(sys.argv[1],quality=90); print(sys.argv[1],s.size)
