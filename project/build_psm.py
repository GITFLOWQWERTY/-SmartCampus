from generate import pim_to_psm
from platform_rules import ROOT, read, save

if __name__=='__main__':
    for version in ('student','extended'):
        pim=read(ROOT/('pim_'+version+'.json'))
        for target in ('web','mobile'):
            psm=pim_to_psm(pim,target)
            save(ROOT/(target+'_psm_'+version+'.json'),psm)
            print(version,target,psm['route'],psm['architecture'].replace(chr(8594),'->'))

