"""English ICON0.PNG: remove the Japanese logo from the original icon and place the English logo."""
import numpy as np,cv2
from PIL import Image
ROOT='H:/work/antiphona_tl'
BOX=(6,12,140,74)           # where the logo sits in the 144x80 icon
def place(logo,box,size):
    a=np.asarray(logo); ys,xs=np.nonzero(a[...,3]>8)
    L=logo.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0; s=min(w/L.width,h/L.height)
    L=L.resize((round(L.width*s),round(L.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',size,(0,0,0,0)); c.alpha_composite(L,((x0+x1-L.width)//2,(y0+y1-L.height)//2)); return c
def main():
    ic=Image.open(f'{ROOT}/iso/PSP_GAME/ICON0.PNG').convert('RGB')
    jp=place(Image.open(f'{ROOT}/build/img_Title_41c20_2.png').convert('RGBA'),BOX,ic.size)
    m=(np.asarray(jp)[...,3]>2).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((9,9),np.uint8))
    bg=cv2.inpaint(np.asarray(ic),m,9,cv2.INPAINT_TELEA)
    out=Image.fromarray(bg).convert('RGBA'); out.alpha_composite(place(Image.open(f'{ROOT}/build/logo_en.png'),(4,10,140,76),ic.size))
    out.convert('RGB').save(f'{ROOT}/build/sys/ICON0.PNG',optimize=True)
    out.resize((576,320),Image.LANCZOS).save(f'{ROOT}/build/sys/icon0_preview.png')
if __name__=='__main__': main()
