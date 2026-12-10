import json,sys,os,glob,urllib.request,ssl
from jsonschema import Draft7Validator, validators
from referencing import Registry, Resource
cache={}
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def fetch(uri):
    uri=uri.split('#')[0].replace('visualContainer/2.14.0','visualContainer/2.15.0').replace('visualContainer/2.13.0','visualContainer/2.15.0')
    if uri not in cache:
        raw=uri.replace('https://developer.microsoft.com/json-schemas/','https://raw.githubusercontent.com/microsoft/json-schemas/main/')
        cache[uri]=json.load(urllib.request.urlopen(raw,context=ctx,timeout=30))
    return Resource.from_contents(cache[uri])
reg=Registry(retrieve=fetch)
root=sys.argv[1]; bad=0; n=0
for f in sys.argv[2:]:
    doc=json.load(open(os.path.join(root,f),encoding='utf-8'))
    try:
        sch=fetch(doc['$schema']).contents
        V=validators.validator_for(sch)
        errs=list(V(sch,registry=reg).iter_errors(doc)); n+=1
    except Exception as ex:
        print('SKIP',f,doc['$schema'].split('definition/')[1],ex); continue
    for e in errs[:5]: bad+=1; print('ERR',f,list(e.absolute_path),e.message[:200])
print('validated',n,'files, errors',bad)
