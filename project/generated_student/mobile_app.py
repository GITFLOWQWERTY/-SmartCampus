import argparse,requests
from flask import Flask,jsonify,request
from wsgiref.simple_server import make_server

EXTENDED = False

def create_app(url):
    app=Flask(__name__)

    @app.get('/mobile/summary')
    def summary():
        try:
            params={}
            if 'min_capacity' in request.args:
                if not EXTENDED or len(request.args.getlist('min_capacity'))!=1:
                    return jsonify(error='invalid min_capacity'),422
                params['min_capacity']=request.args['min_capacity']
            response=requests.get(url.rstrip('/')+'/api/resources',params=params,timeout=1)
            if response.status_code==422:
                return jsonify(error='invalid min_capacity'),422
            response.raise_for_status()
            rows=response.json()['resources']
            if not isinstance(rows,list) or any(type(r['capacity']) is not int or r['capacity']<=0 for r in rows):
                raise ValueError
            result=dict(count=len(rows),seats=sum(r['capacity'] for r in rows))
            if params:
                best=rows[0] if rows else None
                result['recommendation']=None if not best else {
                    'id':best['id'],'spare':best['capacity']-int(params['min_capacity'])}
            return jsonify(result)
        except (requests.RequestException,ValueError,KeyError,TypeError):
            return jsonify(error='upstream unavailable'),503
    return app

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8082)
    p.add_argument('--api-url',default='http://127.0.0.1:8081')
    a=p.parse_args()
    with make_server('127.0.0.1',a.port,create_app(a.api_url)) as s:
        s.serve_forever()
