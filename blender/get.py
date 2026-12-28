import json,urllib.request as u,os,sys
H={'User-Agent':'blender-scene/1.0'}
def j(x):return json.load(u.urlopen(u.Request(x,headers=H)))
def dl(x,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p):open(p,'wb').write(u.urlopen(u.Request(x,headers=H)).read())
