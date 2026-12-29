import sys,os,numpy as np,cv2
from PIL import Image
from rembg import new_session,remove
s=new_session("isnet-general-use")
R=os.environ.get("LIFE800",os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+"/assets/"
for i in sys.argv[1:]:
    im=Image.open(R+f"met/{i}.jpg").convert("RGB"); im.thumbnail((1500,1500),Image.LANCZOS)
    o=remove(im,session=s,post_process_mask=False); a=np.array(o); m=a[...,3]
    m=np.clip((m.astype(np.float32)-20)/215,0,1); a[...,3]=(m*255).astype(np.uint8)
    ys,xs=np.where(m>.3); a=a[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]; Image.fromarray(a).save(R+f"cut/{i}.png"); print(i,a.shape,flush=True)
