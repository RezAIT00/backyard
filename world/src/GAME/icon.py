"""Icon and start picture of the Windows game, from a frame of the film.   python world/src/GAME/icon.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
R = "C:/Backyard/"; B = R + "unreal/Backyard/"; os.makedirs(B + "Build/Windows", exist_ok=True); os.makedirs(B + "Content/Splash", exist_ok=True)
im = Image.open(R + "checks/film/f1260.jpg").convert("RGB"); w, h = im.size; s = int(h * .92); x = int(w * .5 - s / 2); q = im.crop((x, h - s, x + s, h)).resize((256, 256), Image.LANCZOS)
m = Image.new("L", (1024, 1024), 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, 1016, 1016), 200, fill=255); q.putalpha(m.resize((256, 256), Image.LANCZOS)); q.save(B + "Build/Windows/Application.ico", sizes=[(n, n) for n in (256, 128, 64, 48, 32, 24, 16)])
S = Image.new("RGB", (960, 540), (0, 0, 0)); D = ImageDraw.Draw(S); f = ImageFont.truetype("C:/Program Files/Epic Games/UE_5.8/Engine/Content/Slate/Fonts/Roboto-Light.ttf", 40); D.text((480, 254), "Backyard", font=f, fill=(238, 236, 226), anchor="mm"); S.save(B + "Content/Splash/Splash.bmp"); q.save(R + "checks/GAME/icon.png"); print("ok")
