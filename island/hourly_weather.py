import json
import subprocess
from urllib.request import urlopen

url = ("https://api.open-meteo.com/v1/forecast?latitude=-22.91&longitude=-47.06"
       "&current=temperature_2m,weather_code,wind_gusts_10m,is_day,precipitation")
with urlopen(url, timeout=20) as response:
    current = json.load(response)["current"]
code = current["weather_code"]
day = current["is_day"]
if code >= 95:
    icon, label = ("⛈️", "Temporal") if current["precipitation"] or code >= 96 else ("🌩️", "Trovoadas")
elif current["wind_gusts_10m"] >= 60:
    icon, label = "🌬️", "Ventania"
elif code in (71,73,75,77,85,86):
    icon, label = "🌨️", "Neve"
elif code >= 51:
    icon, label = "🌧️", "Chuva"
elif code in (45,48):
    icon, label = "🌫️", "Neblina"
elif code == 3:
    icon, label = "☁️", "Nublado"
elif code in (1,2):
    icon, label = ("🌤️" if day else "☁️"), "Poucas nuvens"
else:
    icon, label = ("☀️" if day else "🌙"), "Céu limpo"
payload = dict(icon=icon, label=label, temp=round(current["temperature_2m"]))
subprocess.run(["busctl","--user","call","br.jgzin.Island","/Island","br.jgzin.Island",
                "weatherAlert","s","hourly-weather:"+json.dumps(payload)],check=True)
print(label, payload["temp"], "°C")
