from flask import Flask,request,jsonify
from wsgiref.simple_server import make_server
import sys,webbrowser
from servers import Pair
from platform_rules import ROOT

app=Flask(__name__)
pair=Pair(ROOT/'generated_extended')

@app.get('/')
def home():
    return (ROOT/'index.html').read_text(encoding='utf-8-sig')

@app.post('/run')
def run():
    if request.headers.get('X-Demo')!='local':
        return '',403
    action=request.get_json()['action']
    if action in ('student','extended'):
        pair.close()
        pair.folder=ROOT/('generated_'+action)
        pair.start('web')
        pair.start('mobile')
    elif action=='stop':
        pair.stop('web')
    elif action=='restore':
        pair.start('web')
    elif action=='exit':
        pair.close()
        return jsonify(done=True)
    return jsonify(version=pair.folder.name,**pair.snapshot(request.get_json().get('minimum') if pair.folder.name=='generated_extended' else None))

if __name__=='__main__':
    with make_server('127.0.0.1',8090,app) as server, pair:
        url='http://127.0.0.1:8090/'
        print(url,flush=True)
        if '--open' in sys.argv: webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
