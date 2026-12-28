from PIL import Image
O='/home/user/tuin/';B='/home/user/tuin-online/assets/beelden/'
for s,d in(('1_achter_in_de_tuin','nu_1'),('terras_zoals_schets','terras_1'),('terras_ooghoogte','terras_2'),*[(x,'v1_%d'%(k+1)) for k,x in enumerate(('ontwerp_1_avond','ontwerp_2_dag','ontwerp_3_vanaf_terras','ontwerp_4_pad_langs_huis','ontwerp_5_bovenaanzicht'))],*[(x,'v2_%d'%(k+1)) for k,x in enumerate(('v2_1_avond','v2_2_dag','v2_3_overkapping_avond','v2_4_onder_de_overkapping','v2_5_doorgang','v2_6_bovenaanzicht','v2_7_terras'))]):
    Image.open(O+s+'.png').convert('RGB').save(B+d+'.webp',quality=86)
