# Static simulation of the toggle bookmarks: apply each bookmark to the page's
# visibility state the way Power BI does ("selected visuals", display only) and
# check what a viewer would get.
import json,sys,glob,os
R=sys.argv[1]+'/Report/definition/'; PG='3c1ed6b01b6c65ac2ced'
ld=lambda p:json.load(open(p,encoding='utf-8'))
vis={os.path.basename(os.path.dirname(f)):ld(f) for f in glob.glob(R+f'pages/{PG}/visuals/*/visual.json')}
bms={ld(f)['name']:ld(f) for f in glob.glob(R+'bookmarks/*.bookmark.json')}
assert {i['name'] for i in ld(R+'bookmarks/bookmarks.json')['items']}==set(bms)
state={n:not v.get('isHidden',False) for n,v in vis.items()}
def tooltip_on(n):
    t=vis[n]['visual'].get('visualContainerObjects',{}).get('visualTooltip',[{}])
    p={k:v for x in t for k,v in x.get('properties',{}).items()}
    return p.get('show',{}).get('expr',{}).get('Literal',{}).get('Value','true')=='true', p.get('section',{}).get('expr',{}).get('Literal',{}).get('Value')
def text(n):
    for t in vis[n]['visual']['objects'].get('text',[]):
        if 'text' in t['properties'] and t.get('selector',{}).get('id')=='default': return t['properties']['text']['expr']['Literal']['Value']
def click(btn):
    assert state[btn], f'{btn} clicked while hidden'
    link=vis[btn]['visual']['visualContainerObjects']['visualLink'][0]['properties']
    assert link['type']['expr']['Literal']['Value']=="'Bookmark'"
    b=bms[link['bookmark']['expr']['Literal']['Value'].strip("'")]
    o=b['options']; assert o['applyOnlyToTargetVisuals'] and o['suppressData']
    vc=b['explorationState']['sections'][PG]['visualContainers']
    assert set(vc)==set(o['targetVisualNames'])
    before=dict(state)
    for n,c in vc.items(): state[n]=c['singleVisual'].get('display',{}).get('mode')!='hidden'
    assert all(state[n]==before[n] for n in state if n not in vc)  # untouched
def visible_btn(names): v=[n for n in names if state[n]]; assert len(v)==1; return text(v[0]),v[0]
T,TC='ff1757280a816102e051','a1f0c3e5b7d9e2f4a6c5'
HB=['a1f0c3e5b7d9e2f4a6c3','a1f0c3e5b7d9e2f4a6c4']; GB=['a1f0c3e5b7d9e2f4a6c1','a1f0c3e5b7d9e2f4a6c2']
GANTT=['b86af08c7445c326a308','fe278c135c5e87e0d243']
assert vis[T]['position']==dict(vis[TC]['position'],tabOrder=vis[T]['position']['tabOrder'])
def report(step):
    tbl=[n for n in (T,TC) if state[n]]; assert len(tbl)==1
    on,sec=tooltip_on(tbl[0])
    print(f"{step:<28} table tooltip={'ON ('+sec+')' if on else 'OFF':<30} hover button={visible_btn(HB)[0]:<16} gantt visible={all(state[g] for g in GANTT)} gantt button={visible_btn(GB)[0]}")
    return on
assert report('open report')
for i in range(2):
    click(visible_btn(HB)[1]); assert not report('click Disable Hover')
    click(visible_btn(GB)[1]); assert not report('click Hide Gantt Charts')
    click(visible_btn(HB)[1]); assert report('click Enable Hover')
    click(visible_btn(GB)[1]); assert report('click Show Gantt Charts')
print('ALL CHECKS PASSED')
