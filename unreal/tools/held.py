"""python held.py        which asset files does some program hold open (an import could not replace them)"""
import ctypes, os, sys, collections
K = ctypes.WinDLL("kernel32", use_last_error=True); K.CreateFileW.restype = ctypes.c_void_p; K.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]; K.CloseHandle.argtypes = [ctypes.c_void_p]
R = "C:/Backyard/unreal/Backyard/Content"; n = 0; H = []
for d, _, fs in os.walk(R):
    for f in fs:
        if not f.endswith((".uasset", ".umap", ".ubulk")): continue
        n += 1; p = os.path.join(d, f); h = K.CreateFileW(p, 0x80010000, 7, None, 3, 0x80, None)      # read + delete access, sharing everything: fails only when another handle does not share delete
        if h in (None, ctypes.c_void_p(-1).value): H.append((ctypes.get_last_error(), os.path.relpath(p, R).replace("\\", "/")))
        else: K.CloseHandle(h)
print(n, "files,", len(H), "held"); [print(*x) for x in H[:int(sys.argv[1]) if len(sys.argv) > 1 else 40]]
from ctypes import wintypes as w
RM = ctypes.WinDLL("rstrtmgr")
class U(ctypes.Structure): _fields_ = [("pid", w.DWORD), ("t", w.FILETIME)]
class P(ctypes.Structure): _fields_ = [("p", U), ("name", w.WCHAR * 256), ("svc", w.WCHAR * 64), ("type", ctypes.c_int), ("status", w.ULONG), ("ses", w.DWORD), ("r", w.BOOL)]
def who(paths):
    s = w.DWORD(); key = ctypes.create_unicode_buffer(33); RM.RmStartSession(ctypes.byref(s), 0, key); A = (w.LPCWSTR * len(paths))(*paths); RM.RmRegisterResources(s, len(paths), A, 0, None, 0, None); need = w.UINT(); n_ = w.UINT(20); I = (P * 20)(); why = w.DWORD(); RM.RmGetList(s, ctypes.byref(need), ctypes.byref(n_), I, ctypes.byref(why)); r = [I[i].p.pid for i in range(n_.value)]; RM.RmEndSession(s); return r
C = collections.Counter(); ex = {}
for e, f in H:
    for pid in who([(R + "/" + f).replace("/", "\\")]): C[pid] += 1; ex.setdefault(pid, []).append(f)
for pid, c in C.most_common(): print("process", pid, "holds", c, "e.g.", ex[pid][:6])
