"""tin and wooden toys, 5 to 30 cm: shown in the dime store window (hero/goods.py) and photographed for the boxes (packshots.py). Origin on the ground"""
from props import *
WOOD = [(.55, .05, .03), (.02, .14, .42), (.70, .42, .03), (.03, .28, .10), (.62, .50, .32)]; RED, CRM, NAVY, YEL = (.52, .03, .02), (.72, .62, .42), (.02, .06, .22), (.72, .42, .03)
def block(m, x, y, z, s, rz, c, rx=0): m.push(Tm(x, y, z + s / 2, rz=rz, rx=rx)); m.box(-s / 2, s / 2, -s / 2, s / 2, -s / 2, s / 2, "oak", np.array(CRM) * 1.0, b=s * .06); [m.push(T_) or m.box(-s * .36, s * .36, -s / 2 - .0004, -s / 2 + .001, -s * .36, s * .36, "satin", c_, b=0) or m.pop() for T_, c_ in ((Tm(), c), (Tm(rz=90), WOOD[1]), (Tm(rx=90), WOOD[2]), (Tm(rz=-90), WOOD[3]))]; m.pop()
def rocket(m, x, y, z, h, c=RED):
    k = h / .30; m.push(Tm(x, y, z)); m.lathe([(r * k, q * k) for r, q in ((.012, .030), (.020, .034), (.030, .060), (.036, .110), (.034, .170), (.026, .220))], "gloss", CRM, n=48); m.lathe([(r * k, q * k) for r, q in ((.0262, .219), (.018, .255), (.008, .285), (.001, .300))], "gloss", c, n=48); m.lathe([(r * k, q * k) for r, q in ((.0365, .100), (.0368, .104), (.0365, .124), (.0360, .128))], "gloss", NAVY, n=48)
    for a in range(3): m.push(Tm(rz=a * 120 + 20)); m.prism([(q[0] * k, q[1] * k) for q in ((.028, .050), (.070, .000), (.074, .022), (.060, .070), (.034, .100))], -.003 * k, .003 * k, "gloss", c, back=True); m.pop()
    m.push(Tm(0, -.034 * k, .150 * k, rx=90)); m.lathe([(.0125 * k, 0), (.0125 * k, .004 * k), (.009 * k, .005 * k)], "chrome", (.6, .6, .6), n=32); m.lathe([(.009 * k, .0035 * k), (.001, .0045 * k)], "gloss", (.05, .20, .40), n=32); m.pop(); m.pop()
def ball(m, x, y, r, c, mt="gloss", z=0., n=48, k=25): m.lathe([(r * math.sin(t), z + r - r * math.cos(t)) for t in np.linspace(.001, math.pi - .001, k)], mt, c, n=n, at=(x, y, 0))
def lorry(m, k, rg, load=True):
    """k 0 = red lorry with a yellow bed, 7 = fire engine. 30 cm long, front to +x"""
    cc = RED if k == 0 else (.50, .025, .02); L_ = .30; g = lambda *q, mt="gloss", c=cc, b=.004: m.box(*q, mt, c, b=b)          # a tin lorry: chassis, cab, bonnet, load or ladder
    g(-.15, .15, -.042, .042, .028, .040, c=NAVY); g(.045, .098, -.045, .045, .040, .112, b=.012); g(.090, .150, -.040, .040, .040, .078, b=.014); g(.052, .092, -.0462, .0462, .078, .104, mt="satin", c=(.03, .05, .07), b=.004); g(.0962, .0995, -.036, .036, .080, .104, mt="satin", c=(.03, .05, .07), b=.004); g(.148, .1535, -.034, .034, .046, .070, mt="chrome", c=(.6, .6, .58), b=.003); g(.150, .158, -.046, .046, .030, .040, mt="chrome", c=(.6, .6, .58), b=.004)
    for x in (-.095, .105):
        for s in (-1, 1): m.push(Tm(x, s * .046, .026, rx=90)); m.lathe([(.012, -.010), (.024, -.010), (.026, -.006), (.026, .006), (.024, .010), (.012, .010)], "rubber", (.03, .03, .03), n=40); m.lathe([(.013, -.0105), (.013, .0105)], "gloss", YEL, n=32); m.pop()
    [m.push(Tm(.153, s * .028, .062, ry=90)) or m.lathe([(.008, 0), (.008, .004), (.001, .006)], "gloss", (.8, .75, .55), n=24) or m.pop() for s in (-1, 1)]
    if k == 0: [g(*q, c=YEL, b=.003) for q in ((-.150, .040, -.048, -.044, .042, .080), (-.150, .040, .044, .048, .042, .080), (-.150, -.146, -.048, .048, .042, .080), (.036, .040, -.048, .048, .042, .080), (-.150, .040, -.048, .048, .040, .044))]; [block(m, -.12 + i * .042, rg.uniform(-.018, .018), .044, .030, rg.uniform(-20, 20), WOOD[i]) for i in range(4)]
    else:
        g(-.150, .040, -.044, .044, .040, .076, b=.006); [g(-.148, .10, y - .003, y + .003, .118, .124, mt="chrome", c=(.65, .64, .6), b=.001) for y in (-.018, .018)]; [g(x - .002, x + .002, -.018, .018, .119, .123, mt="chrome", c=(.65, .64, .6), b=.0008) for x in np.linspace(-.14, .09, 12)]; [g(x - .003, x + .003, -.02, .02, .074, .120, c=CRM, b=.001) for x in (-.13, .02)]; m.lathe([(.008, .112), (.009, .124), (.001, .128)], "gloss", (.02, .10, .5), n=24, at=(.072, 0, 0)); [m.push(Tm(-.10 + i * .055, -.0445, .058, rx=90)) or m.lathe([(.012, 0), (.012, .002), (.001, .0022)], "gloss", YEL, n=28) or m.pop() for i in range(3)]

def tower(m, rg, n=15):
    for i in range(n):
        m.push(Tm(rg.normal(0, .001), rg.normal(0, .001), i * .0152, rz=(i % 2) * 90 + rg.uniform(-2, 2)))
        for q in (-.025, 0, .025):
            if i < 2 or q == 0 or rg.random() < .74: m.box(-.0375, .0375, q - .0122, q + .0122, 0, .0151, "oak", np.array(CRM) * rg.uniform(.75, 1.1), b=.0012)
        m.pop()
def top_(m, x, y, z, s, c1, c2, rz):
    """a spinning top lying down: touches the floor with its tip and its rim"""
    pr = [(.001, 0), (.004, .004), (.020, .030), (.042, .046), (.046, .054), (.040, .062), (.018, .070), (.006, .076), (.0055, .108), (.008, .112), (.001, .116)]; m.push(Tm(x, y, z, rz=rz) @ Tm(rx=49.4)); [m.lathe([(a * s, b_ * s) for a, b_ in pr[i:i + 2]], "gloss", c1 if i % 2 else c2, n=40, cap=False) for i in range(len(pr) - 1)]; m.pop()
