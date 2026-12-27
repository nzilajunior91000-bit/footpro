from montage import *
from PIL import ImageEnhance
import onnxruntime as ort
S=1;c=Image.open('k.png').convert('RGB').resize((W,H),Image.LANCZOS)
s=ort.InferenceSession('modnet.onnx',providers=['CPUExecutionProvider']);x=np.asarray(c.resize((576,1024),Image.BILINEAR),np.float32)/127.5-1
q=np.clip((s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]-.3)/.4,0,1);m=Image.fromarray((q*255).astype('uint8')).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))
c=c.convert('RGBA');f=c.copy();txt(f,(W/2,505),'Mercato',F(SANS,238),FE,1,'ms');f=Image.composite(c,f,m)
p=feuille(860,420);d=ImageDraw.Draw(p);d.rectangle((0,0,860,112),fill=FE);d.text((430,58),'JANVIER 2027',font=F(SANS,64),fill=(255,255,255),anchor='mm')
d.text((430,196),'Saisis ton',font=F(SEMI,62),fill=ENCRE,anchor='mm');d.text((430,312),'opportunité',font=F(SERIF,176),fill=FE,anchor='mm')
o=objet(papier(p),-2.2,0);poser(f,o,W/2-o.width/2,1390-o.height/2);txt(f,(W/2,1735),'footpro.site',F(SEMI,50),BLANC,1,'ms',220)
f.convert('RGB').save('FOOTPRO-couverture.jpg',quality=93);f.convert('RGB').resize((540,960)).save('cv.jpg')
