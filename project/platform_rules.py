import argparse, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def pim_to_psm(pim,target):
    if target not in ('web','mobile') or pim['model_level']!='PIM':
        raise ValueError('Invalid model or platform')
    web=target=='web'
    extra=any(op['name']=='filterByCapacity' for op in pim['operations'])
    return dict(model_level='PSM',project=pim['project'],target=target,
        language='Python',framework='Flask',
        route='/api/resources' if web else '/mobile/summary',
        architecture='catalog API' if web else 'BFF → catalog API',
        payload=(['id','label','capacity'] if web
                 else ['count','seats']+(['recommendation'] if extra else [])),
        traces=(['R1','R2'] if web else ['R2','R3'])+(['R4'] if extra else []),
        resources=pim['resources'],
        **({'query':'min_capacity','condition':'capacity >= min_capacity','invalid':422,
            'range':[1,999999999],'optional':True,'rank':['capacity','id'],'empty_recommendation':None} if extra else {}))

def generate(cim,transform,out):
    pim=transform(cim)
    targets={t:pim_to_psm(pim,t) for t in ('web','mobile')}
    tests={'R1':'test_http_targets','R2':'test_invalid_capacity',
           'R3':'test_http_targets','R4':'test_change_to_http'}
    traces={}
    for req in pim['requirements']:
        key=req['id']
        traces[key]=dict(statement=req['statement'],
            operations=[op['name'] for op in pim['operations'] if key in op['traces']],
            invariants=[i['expression'] for i in pim['invariants'] if key in i['traces']],
            routes={t:v['route'] for t,v in targets.items() if key in v['traces']},
            test='test_models.py::'+tests[key])
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    save(out/'pim.json',pim)
    save(out/'traceability.json',traces)
    for t,v in targets.items():
        save(out/(t+'_psm.json'),v)
        source=(ROOT/(t+'_template.py')).read_text(encoding='utf-8-sig')
        (out/(t+'_app.py')).write_text(source.replace('EXTENDED = False','EXTENDED = '+str('R4' in traces)),encoding='utf8')
    return traces

def cli(transform,version):
    p=argparse.ArgumentParser()
    p.add_argument('--cim',type=Path,default=ROOT/('cim_'+version+'.json'))
    p.add_argument('--out',type=Path,default=ROOT/('generated_'+version))
    args=p.parse_args()
    traces=generate(read(args.cim),transform,args.out)
    print('Generated 6 artifacts; requirements',','.join(traces),'traced')
