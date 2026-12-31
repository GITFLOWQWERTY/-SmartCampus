import argparse,json
from pathlib import Path
from flask import Flask,jsonify,request
from wsgiref.simple_server import make_server

def create_app():
    model=json.loads(Path(__file__).with_name('web_psm.json').read_text(encoding='utf8'))
    app=Flask(__name__)
    app.json.ensure_ascii=False

    @app.get(model['route'])
    def resources():
        rows=model['resources']
        if 'min_capacity' in request.args:
            raw=request.args['min_capacity']
            if ('query' not in model or len(request.args.getlist('min_capacity'))!=1
                or not raw.isascii() or not raw.isdigit() or len(raw)>9 or int(raw)<1):
                return jsonify(error='invalid min_capacity'),422
            rows=[r for r in rows if r['capacity']>=int(raw)]
            rows=sorted(rows,key=lambda r:tuple(r[k] for k in model['rank']))
        return jsonify(resources=rows)
    return app

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8081)
    with make_server('127.0.0.1',p.parse_args().port,create_app()) as s:
        s.serve_forever()
