"""contact.py OUT.jpg cols w folder name... : contact sheet; folder may be a,b to put a next to b"""
import sys, os; from PIL import Image, ImageDraw
out, cols, w, fo, *names = sys.argv[1:]; cols, w = int(cols), int(w); h = w*9//16; F = fo.split(","); T=[(n,f) for n in names for f in F]; o = Image.new("RGB",(cols*w, ((len(T)+cols-1)//cols)*h))
for i,(n,f) in enumerate(T):
    p = next((f"{f}/{n}{e}" for e in (".png",".jpg") if os.path.exists(f"{f}/{n}{e}")), None)
    if p: o.paste(Image.open(p).convert("RGB").resize((w,h), Image.LANCZOS), (i%cols*w, i//cols*h))
    ImageDraw.Draw(o).text((i%cols*w+6, i//cols*h+6), n, fill="red")
o.save(out, quality=88)
