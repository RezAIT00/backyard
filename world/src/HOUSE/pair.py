# pair.py OUT NAME...   film/Cycles reference left, Unreal right, one sheet   (ref: checks/film or checks/HOUSE/ref, ours: checks/HOUSE/ue3)
import sys, os
from PIL import Image
R = 'C:/Backyard/checks/'; o, N = sys.argv[1], sys.argv[2:]; W, H = 900, 506
S = Image.new('RGB', (W * 2 + 6, len(N) * (H + 4)))
for i, n in enumerate(N):
    a = next((p for p in (f'{R}film/{n}.jpg', f'{R}HOUSE/ref/{n}.png') if os.path.exists(p)), None)
    for j, f in enumerate((a, f'{R}HOUSE/ue3/{n}.png')):
        if f and os.path.exists(f): S.paste(Image.open(f).convert('RGB').resize((W, H)), (j * (W + 6), i * (H + 4)))
S.save(f'{R}HOUSE/{o}.jpg', quality=90)
