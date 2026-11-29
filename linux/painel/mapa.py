import concurrent.futures, fcntl, json, math, pathlib, sys, time, urllib.request
from tempfile import NamedTemporaryFile

cache=pathlib.Path.home()/'.cache/jgzin-mapa-osm'
cache.mkdir(exist_ok=True)
x,y,w,h=map(float,sys.argv[1:5])
zoom=int(sys.argv[5]) if len(sys.argv)>5 else 9
assert zoom in (9,14)
grid=2**zoom
def tile(pos):
    col,row=pos
    name=f'{zoom}-{col%grid}-{row}'
    file=cache/(name+'.png')
    with (cache/(name+'.lock')).open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not file.exists() or time.time()-file.stat().st_mtime>7*86400:
            req=urllib.request.Request(f'https://tile.openstreetmap.org/{zoom}/{col%grid}/{row}.png',headers={'User-Agent':'Abacatao-KDE-WeatherPanel/1.0'})
            try:
                with urllib.request.urlopen(req,timeout=7) as response: data=response.read(1000000)
                if data.startswith(b'\x89PNG\r\n\x1a\n'):
                    with NamedTemporaryFile(dir=cache,delete=False) as tmp: tmp.write(data)
                    pathlib.Path(tmp.name).replace(file)
            except OSError: pass
    return dict(col=col,row=row,url=file.as_uri()) if file.exists() else None
positions=[(a,b) for a in range(math.floor(x-w/512),math.ceil(x+w/512)) for b in range(max(0,math.floor(y-h/512)),min(grid,math.ceil(y+h/512)))]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    print(json.dumps([t for t in pool.map(tile,positions) if t]))
