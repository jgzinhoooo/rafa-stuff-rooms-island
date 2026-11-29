import subprocess,sys,pathlib
import concurrent.futures, datetime, json, urllib.request, xml.etree.ElementTree as ET

def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Painel-KDE/1.0'}),timeout=8) as r:
        return r.read(3500000)

from html.parser import HTMLParser
import math
class Photo(HTMLParser):
    image=''
    def handle_starttag(self,tag,attrs):
        src=dict(attrs).get('src') or ''
        if tag=='img' and not self.image and src.startswith('https://') and not any(v in src.lower() for v in ('pixel','tracking','1x1','logo-agenciabrasil','/ebc.png','/ebc.gif','loading_v2')):
            self.image=src

def news(url, football=False):
    rows=[]
    for item in ET.fromstring(fetch(url)).findall('./channel/item'):
        title=item.findtext('title','').strip()
        link=item.findtext('link','').strip()
        if title and link.startswith('https://') and (not football or '/futebol/' in link):
            photo=Photo()
            photo.feed(item.findtext('description',''))
            rows.append(dict(title=title,url=link,image=photo.image))
            if len(rows)==6:break
    return rows[:6]

def location():
    import time
    try:
        lat,lon,stamp=json.loads((pathlib.Path.home()/'.cache/jgzin-clima-local.json').read_text())
        if 0<=time.time()-stamp<86400 and -90<=lat<=90 and -180<=lon<=180:
            return 'sua região',lat,lon,False
    except (ValueError,OSError,TypeError):
        pass
    return 'Campinas',-22.91,-47.06,True

def weather():
    city,lat,lon,fallback=location()
    w=json.loads(fetch(f'https://api.open-meteo.com/v1/forecast?latitude={lat:.2f}&longitude={lon:.2f}&current=temperature_2m,weather_code&hourly=weather_code&forecast_hours=6&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=2'))
    codes=[w['current']['weather_code'],*w['hourly']['weather_code']]
    alert=next((label for numbers,label in [({95,96,99},'Trovoadas previstas'),({65,82},'Chuva forte prevista')] if any(c in numbers for c in codes)), '')
    detail=''
    if alert:
        targets={95,96,99} if alert=='Trovoadas previstas' else {65,82}
        idx=next((i for i,c in enumerate(w['hourly']['weather_code']) if c in targets),None)
        when='agora' if codes[0] in targets else ('por volta das '+w['hourly']['time'][idx][11:16] if idx is not None else 'nas próximas seis horas')
        detail=f"{alert} em {city}, {when}."
        if any(c in {96,99} for c in codes):
            alert='Trovoadas com granizo'
            detail+=' Há possibilidade de granizo.'
    worker=pathlib.Path(__file__).with_name('tempestade.py')
    subprocess.Popen([sys.executable,str(worker),(city+'|'+alert if alert else ''),detail],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    zoom=9 if fallback else 14
    grid=2**zoom
    x=(lon+180)/360*grid
    y=(1-math.asinh(math.tan(math.radians(max(-85,min(85,lat)))))/math.pi)/2*grid
    return dict(zoom=zoom,mapX=x,mapY=y,city=city+(' (referência)' if fallback else ''),temp=round(w['current']['temperature_2m']),hi=round(w['daily']['temperature_2m_max'][0]),lo=round(w['daily']['temperature_2m_min'][0]),alert=alert)

def currency():
    data=json.loads(fetch('https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL'))
    return '   ·   '.join(name+' R$ '+format(float(data[key]['bid']),'.2f').replace('.',',') for key,name in [('USDBRL','Dólar'),('EURBRL','Euro')])

jobs=dict(weather=weather,currency=currency,football=lambda:news('https://ge.globo.com/rss/ge/',True),news=lambda:news('https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml'))
with concurrent.futures.ThreadPoolExecutor() as pool:
    pending={k:pool.submit(f) for k,f in jobs.items()}
    result={}
    for k,f in pending.items():
        try: result[k]=f.result()
        except Exception: pass
print(json.dumps(result))
