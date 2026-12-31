from pathlib import Path
import subprocess,sys,time,socket
from client_practical10 import measure

class Pair:
    def __init__(self,folder,web=8081,mobile=8082):
        self.folder=Path(folder)
        self.ports={'web':web,'mobile':mobile}
        self.procs={}

    def start(self,name):
        if name in self.procs:
            return
        port=self.ports[name]
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',port))
        cmd=[sys.executable,str(self.folder/(name+'_app.py')),'--port',str(port)]
        if name=='mobile':
            cmd.extend(['--api-url','http://127.0.0.1:'+str(self.ports['web'])])
        p=self.procs[name]=subprocess.Popen(cmd)
        for i in range(150):
            if p.poll() is not None:
                break
            with socket.socket() as sock:
                sock.settimeout(.1)
                if sock.connect_ex(('127.0.0.1',port))==0:
                    return
            time.sleep(.03)
        self.stop(name)
        raise RuntimeError('Server startup failed')

    def stop(self,name):
        p=self.procs.pop(name,None)
        if p:
            p.terminate()
            p.wait(timeout=5)

    def close(self):
        for key in list(self.procs):
            self.stop(key)

    def __enter__(self):
        try:
            for name in self.ports:
                self.start(name)
            return self
        except BaseException:
            self.close()
            raise

    def __exit__(self,*args):
        self.close()

    def snapshot(self,minimum=None):
        return dict(measure(**self.ports,minimum=minimum),pid={k:p.pid for k,p in self.procs.items()})
