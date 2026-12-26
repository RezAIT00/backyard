"""mem.py: a line with the most memory this process ever promised (GB)"""
import ctypes
from ctypes import wintypes as w
class C(ctypes.Structure): _fields_ = [("cb", w.DWORD), ("pf", w.DWORD)] + [(n, ctypes.c_size_t) for n in ("pws", "ws", "qpp", "qp", "qnp", "qn", "page", "peak")]
def peak():
    c = C(); c.cb = ctypes.sizeof(C); k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = w.HANDLE; f = ctypes.windll.psapi.GetProcessMemoryInfo; f.argtypes = [w.HANDLE, ctypes.POINTER(C), w.DWORD]; f(k.GetCurrentProcess(), ctypes.byref(c), c.cb); return f"{c.page / 2**30:.1f} GB now, {c.peak / 2**30:.1f} GB at most"
