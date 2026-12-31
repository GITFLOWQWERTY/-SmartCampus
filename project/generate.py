"""Базове перетворення для вимог R1–R3."""
def cim_to_pim(cim):
    if not isinstance(cim, dict) or set(cim) - {'requirements','resources','project'} or not {'requirements','resources'} <= set(cim):
        raise ValueError('Expected requirements and resources')
    project = cim.get('project','SmartCampus')
    if not isinstance(project,str) or not project.strip():
        raise ValueError('Invalid project')
    req = cim['requirements']
    if not isinstance(req, list) or len(req) != 3 or any(
        not isinstance(r, dict) or set(r) != {'id','statement'}
        or not isinstance(r['id'], str) or not isinstance(r['statement'], str)
        or not r['statement'].strip() for r in req
    ) or {r['id'] for r in req} != {'R1','R2','R3'}:
        raise ValueError('Exactly R1, R2, R3 with statements required')
    resources = cim['resources']
    if not isinstance(resources, list) or not resources:
        raise ValueError('Nonempty resources list required')
    result, ids = [], set()
    for r in resources:
        if not isinstance(r, dict) or set(r) != {'id', 'name', 'seats'}:
            raise ValueError('Resource must contain id/name/seats')
        if not isinstance(r['id'], str) or not r['id'].strip() or r['id'] in ids:
            raise ValueError('Resource id must be nonempty and unique')
        if not isinstance(r['name'], str) or not r['name'].strip():
            raise ValueError('Resource name must be nonempty')
        if type(r['seats']) is not int or r['seats'] <= 0:
            raise ValueError('Resource seats must be a positive integer')
        ids.add(r['id'])
        result.append({'id': r['id'], 'label': r['name'], 'capacity': r['seats']})
    return {
        'model_level':'PIM', 'project':project, 'requirements':req,
        'entity':{'name':'Resource','fields':{'id':'String','label':'String','capacity':'Integer'}},
        'resources':result,
        'invariants':[{'expression':x,'traces':['R2']} for x in ('capacity > 0','id unique')],
        'operations':[
            {'name':'listResources','returns':'Resource[]','traces':['R1','R2']},
            {'name':'summarizeResources','returns':'Summary(count, seats)','traces':['R3']}
        ]
    }

from platform_rules import pim_to_psm, cli

if __name__ == '__main__':
    cli(cim_to_pim,'student')
