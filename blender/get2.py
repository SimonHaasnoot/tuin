from get import j,dl
import json
def model(a,res='1k'):
    b=j(f'https://api.polyhaven.com/files/{a}')['blend'][res]['blend']
    dl(b['url'],f'assets/{a}/{a}.blend')
    for p,v in b['include'].items(): dl(v['url'],f'assets/{a}/{p}')
def tex(a,res='2k'):
    f=j(f'https://api.polyhaven.com/files/{a}')
    for k,o in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
        dl(f[k][res]['jpg']['url'],f'assets/tex/{a}_{o}.jpg')
for a in ['shrub_01','shrub_04','nettle_plant','dandelion_01','weed_plant_02']: model(a)
for a in ['herringbone_pavement','coast_sand_01','concrete_floor_02','grass_ground']: tex(a)
dl(j('https://api.polyhaven.com/files/mud_road_puresky')['hdri']['4k']['hdr']['url'],'assets/sky.hdr')
