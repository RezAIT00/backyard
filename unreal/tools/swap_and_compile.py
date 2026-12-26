"""python swap_and_compile.py TARGET      compiles while other Unreals are running. Windows keeps a loaded DLL locked against writing but not against renaming: the files in use move to old/, a copy takes their place and the linker may replace it"""
import os, sys, shutil, subprocess, time
def main():
    P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Backyard"); B = os.path.join(P, "Binaries", "Win64"); O = os.path.join(B, "old"); os.makedirs(O, exist_ok=True)
    for f in os.listdir(O):
        try: os.remove(os.path.join(O, f))      # nobody has it open any more
        except OSError: pass
    t = str(int(time.time()))
    for m in ("Backyard", "BackyardEditor"):
        for e in ("dll", "pdb"):
            x = os.path.join(B, f"UnrealEditor-{m}.{e}"); o = os.path.join(O, f"{m}-{t}.{e}")
            if not os.path.exists(x): continue
            os.rename(x, o)
            try: shutil.copy2(o, x)
            except OSError as er: os.rename(o, x); sys.exit(f"error: could not copy {x}: {er}")
    sys.exit(subprocess.call(["cmd.exe", "/c", "C:\\Program Files\\Epic Games\\UE_5.8\\Engine\\Build\\BatchFiles\\Build.bat", sys.argv[1], "Win64", "Development", "-Project=" + os.path.join(P, "Backyard.uproject"), "-WaitMutex", "-NoHotReload", "-MaxParallelActions=6"]))
if __name__ == "__main__": main()
