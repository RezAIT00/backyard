import zipfile,json,re,sys,pathlib
A=pathlib.Path(__file__).resolve().parents[3]/'assets/SOUND'
Z=zipfile.ZipFile(A/'meta.zip')
D={k:v for n in Z.namelist() if 'clips_info' in n for k,v in json.load(Z.open(n)).items() if 'zero' in v['license']}
if __name__=='__main__':
 for q in sys.argv[1:]:
  print(q,' '.join((k+':'+v['title'][:30]) for k,v in list(filter(lambda a: re.search(q,a[1]['title'],re.I),D.items()))[:12]).encode('ascii','replace').decode())
