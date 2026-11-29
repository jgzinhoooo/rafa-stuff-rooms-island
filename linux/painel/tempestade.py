import fcntl
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME', pathlib.Path.home()/'.local/state'))/'jgzin-clima'

def process(kind, message, run=subprocess.run):
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        saved = STATE/'episodio'
        previous = saved.read_text() if saved.exists() else ''
        if kind == previous:
            return
        if kind:
            def sound(name):
                run(['ffplay','-v','error','-nodisp','-autoexit','-volume','45',str(ROOT/'sons'/name)],timeout=40)
            sound('eas.mp3')
            run(['busctl','--user','call','br.jgzin.Island','/Island','br.jgzin.Island','weatherAlert','s',message],timeout=5,check=True)
            sound('msn.mp3')
        temp=STATE/'episodio.new'
        temp.write_text(kind)
        temp.replace(saved)

if __name__=='__main__':
    process(*sys.argv[1:3])
