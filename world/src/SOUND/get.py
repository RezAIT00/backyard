from find import *
import subprocess,concurrent.futures
def curl(url):
 return subprocess.run(['curl.exe','-fsSL','--max-time','20',url],capture_output=True).stdout
def get(k):
 f=A/(k+'.mp3')
 if f.exists():return
 assert k in D
 h=curl('https://freesound.org/s/'+k+'/').decode(errors='ignore')
 m=re.search(r'https://cdn.freesound.org/previews/\d+/'+k+r'_\d+-lq.mp3',h)
 if not m or 'publicdomain/zero/' not in h: print('skip',k,flush=True);return
 b=curl(m[0].replace('lq','hq')) or curl(m[0])
 if b:f.write_bytes(b)
 else:print('failed',k)
with concurrent.futures.ThreadPoolExecutor(5) as e:list(e.map(get,sys.argv[1:]))
