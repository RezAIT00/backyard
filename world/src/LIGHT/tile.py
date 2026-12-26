"""tile.py DIR OUT name name ...   pictures of a run in two columns"""
import sys; from PIL import Image
d,o,*n=sys.argv[1:]; W,H=960,540; S=Image.new("RGB",(W*2,H*((len(n)+1)//2)))
for i,k in enumerate(n): S.paste(Image.open(f"{d}/{k}.png").convert("RGB").resize((W,H),Image.LANCZOS),((i%2)*W,(i//2)*H))
S.save(o,quality=90)
