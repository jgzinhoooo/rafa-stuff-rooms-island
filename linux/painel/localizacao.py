import json, os, pathlib, time
from gi.repository import Gio, GLib
bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
portal='org.freedesktop.portal.Desktop'
root='/org/freedesktop/portal/desktop'
iface='org.freedesktop.portal.Location'
def call(name,args):
    return bus.call_sync(portal,root,iface,name,args,None,0,10000,None).unpack()[0]
token='jgzin_clima_'+str(os.getpid())
session=call('CreateSession',GLib.Variant('(a{sv})',({'session_handle_token':GLib.Variant('s',token),'accuracy':GLib.Variant('u',5)},)))
loop=GLib.MainLoop()
cache=pathlib.Path.home()/'.cache/jgzin-clima-local.json'
def update(conn,sender,path,interface,signal,args):
    handle,data=args.unpack()
    if handle!=session:return
    lat,lon=data.get('Latitude'),data.get('Longitude')
    if lat is None or lon is None or not(-90<=lat<=90 and -180<=lon<=180):return
    tmp=cache.with_suffix('.tmp')
    tmp.write_text(json.dumps([round(lat,5),round(lon,5),time.time()]))
    tmp.replace(cache)
bus.signal_subscribe(portal,iface,'LocationUpdated',root,None,0,update)
def response(conn,sender,path,interface,signal,args):
    if args.unpack()[0]!=0:
        print("Pedido de localização encerrado pelo portal:", args.unpack()[0],flush=True);loop.quit()
req=call('Start',GLib.Variant('(osa{sv})',(session,'',{})))
bus.signal_subscribe(portal,'org.freedesktop.portal.Request','Response',req,None,0,response)
loop.run()
