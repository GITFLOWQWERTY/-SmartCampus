from platform_rules import ROOT,save
from servers import Pair

if __name__=='__main__':
    with Pair(ROOT/'generated_student') as base:
        data={'base':base.snapshot()}
    with Pair(ROOT/'generated_extended') as r4:
        for minimum in (10,12,30,45,46,0,'abc'):
            data[str(minimum)]=r4.snapshot(minimum)
        data['extended']=r4.snapshot(30)
        r4.stop('web')
        data['failure']=r4.snapshot(30)
        r4.start('web')
        data['restored']=r4.snapshot(30)
    assert [v['mobile']['status'] for v in data.values()]==[200,200,200,200,200,200,422,422,200,503,200]
    assert data['restored']['mobile']==data['extended']['mobile']
    save(ROOT/'results/evidence.json',data)
    for k,v in data.items():
        print(k,v['web']['size'],v['mobile'])
