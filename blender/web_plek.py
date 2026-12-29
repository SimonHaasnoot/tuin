"""beeldjes per standpunt (web/plek.js) naar webp"""
import glob,os
from PIL import Image
for f in glob.glob('plek/*.png'):Image.open(f).convert('RGB').resize((320,200),Image.LANCZOS).save('/home/user/tuin-online/assets/plek/'+os.path.basename(f)[:-3]+'webp',quality=78)
