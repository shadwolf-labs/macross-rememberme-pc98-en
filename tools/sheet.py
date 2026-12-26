"""contact sheet of screenshots: sheet.py OUT.png COLUMNS PICTURE..."""
import sys
from PIL import Image
o,cols,*f=sys.argv[1:]; cols=int(cols); im=[Image.open(x).convert('RGB') for x in f]; w,h=im[0].size; s=float(640*1.0/w)*0.62; W,H=int(w*s),int(h*s)
r=Image.new('RGB',(W*cols,H*(-(-len(im)//cols))))
for i,x in enumerate(im): r.paste(x.resize((W,H),Image.LANCZOS),(i%cols*W,i//cols*H))
r.save(o)
