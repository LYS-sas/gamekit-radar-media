import json,base64,sys
raw=json.load(open(sys.argv[1])); txt=raw[0]['text']
arr,_=json.JSONDecoder().raw_decode(txt)
for o in arr:
    b=base64.b64decode(o['d'].split(',',1)[1]); open(f"{sys.argv[2]}f{o['t']}.jpg",'wb').write(b); print(o['t'],o['ad'],len(b))
