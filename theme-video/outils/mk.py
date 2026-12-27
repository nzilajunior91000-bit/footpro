import sys,subprocess,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from montage import MOTS
o=ort.SessionOptions();o.intra_op_num_threads=1
s=ort.InferenceSession('modnet.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
k=int(sys.argv[1]);p=subprocess.Popen('ffmpeg -v error -i petit.mkv -f rawvideo -pix_fmt rgb24 -'.split(),stdout=subprocess.PIPE);i=0
while True:
    b=p.stdout.read(576*1024*3)
    if len(b)<576*1024*3:break
    if i%4==k and any(a-.05<=i/30<=c+.05 for a,c,*_ in MOTS):
        im=Image.frombytes('RGB',(576,1024),b);x=np.asarray(im,np.float32)/127.5-1
        q=np.clip((s.run(None,{n:x.transpose(2,0,1)[None]})[0][0,0]-.3)/.4,0,1);Image.fromarray((q*255).astype('uint8')).resize((1080,1920),Image.BICUBIC).filter(ImageFilter.GaussianBlur(.9)).save(f'mask/{i:04d}.png',compress_level=1)
    i+=1
