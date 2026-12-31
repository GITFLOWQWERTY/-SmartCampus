import requests

def measure(web=8081,mobile=8082,minimum=None):
    result={}
    for name,port,path in [('web',web,'/api/resources'),('mobile',mobile,'/mobile/summary')]:
        try:
            r=requests.get(f'http://127.0.0.1:{port}'+path,params={"min_capacity":minimum},timeout=3)
            result[name]=dict(status=r.status_code,body=r.json(),size=len(r.content))
        except requests.ConnectionError:
            result[name]=dict(status=None,body=None,size=None)
    return result

if __name__=='__main__':
    for name,r in measure().items():
        print(name,r['status'],r['body'],'JSON bytes:',r['size'])
