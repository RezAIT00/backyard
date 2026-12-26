# newonly.py NEW OLD : lines of the flash lists that only NEW has (same place within 60 px and 0.15 s = same thing)
import re,sys,glob,os
def rd(n):
    fs=[f'film/{n}_check.txt'] if os.path.exists(f'film/{n}_check.txt') else sorted(glob.glob(f'film/{n}_f[0-9]*.txt'))
    r=[]
    for f in fs:
        for l in open(f,encoding='utf8',errors='replace'):
            m=re.match(r'([\d.]+)s at (\d+),(\d+) strength ([\d.]+)',l)
            if m: r.append(tuple(map(float,m.groups())))
    return r
a,b=rd(sys.argv[1]),rd(sys.argv[2])
o=[x for x in a if not any(abs(x[0]-y[0])<.15 and abs(x[1]-y[1])<80 and abs(x[2]-y[2])<80 for y in b)]
print(len(a),'lines new,',len(b),'old, only new:',len(o))
for x in sorted(o): print('%.2fs at %d,%d strength %.0f'%x)
