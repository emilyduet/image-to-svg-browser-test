"""EmilyDuet 實測：把 in/ 的每張圖交給 baidu/Unlimited-SVG，記錄時間、token、檔案大小。
改自官方 infer_hf.py（MIT）。用法：python run_test.py [溫度]"""
import os,re,sys,json,time
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
import torch
from PIL import Image,ImageOps
from safetensors.torch import load_file
from transformers import AutoModel,AutoTokenizer
T=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
only=sys.argv[2:] 
M='model'; out=Path('out')/f't{T:g}'; out.mkdir(parents=True,exist_ok=True)
def flat(im):
    if im.mode not in('RGBA','LA','PA') and 'transparency' not in im.info: return im.convert('RGB')
    r=im.convert('RGBA'); w=Image.new('RGB',r.size,(255,255,255)); w.paste(r,mask=r.getchannel('A')); return w
t0=time.time()
tok=AutoTokenizer.from_pretrained(M,trust_remote_code=True)
model=AutoModel.from_pretrained(M,trust_remote_code=True,use_safetensors=True,torch_dtype=torch.bfloat16,attn_implementation='eager',low_cpu_mem_usage=False,state_dict=load_file(next(Path(M).glob('model*.safetensors')))).eval().cuda()
load=time.time()-t0; print('load',round(load,1),flush=True)
og=model.generate; N={}
def gen(*a,**k):
    k.pop('temperature',None); k.update(max_new_tokens=int(os.environ.get("MAXTOK","30000")),no_repeat_ngram_size=0,repetition_penalty=1,do_sample=T>0)
    if T>0: k['temperature']=T
    r=og(*a,**k); N['n']=int(r.shape[1]); return r
model.generate=gen
res={}
for f in sorted(Path('input').glob('*.png')):
    if only and f.stem not in only: continue
    torch.manual_seed(0); torch.cuda.reset_peak_memory_stats()
    with TemporaryDirectory() as d:
        p=Path(d)/'input.png'
        with Image.open(f) as im: ImageOps.pad(flat(ImageOps.exif_transpose(im)),(2048,2048),method=Image.Resampling.BICUBIC,color=(127,127,127)).save(p)
        t=time.time()
        with torch.inference_mode(): raw=model.infer(tok,prompt='<image> SVG:',image_file=str(p),output_path=d,base_size=2048,image_size=2048,crop_mode=False,eval_mode=True)
        dt=time.time()-t
    (out/(f.stem+'.txt')).write_text(raw,encoding='utf-8')
    m=re.search(r'<svg\b.*?</svg>',raw,re.S); ok=False
    if m:
        try: ElementTree.fromstring(m.group()); ok=True
        except Exception as e: print('xml error',e)
        (out/(f.stem+'.svg')).write_text(m.group(),encoding='utf-8')
    res[f.stem]=dict(seconds=round(dt,1),out_tokens=len(tok.encode(raw)),valid=ok,svg_kb=round(len(raw.encode())/1024,1),png_kb=round(f.stat().st_size/1024,1),peak_gb=round(torch.cuda.max_memory_allocated()/1e9,1),text=re.findall(r'<text[^>]*>(.*?)</text>',raw,re.S))
    print(f.stem,json.dumps(res[f.stem],ensure_ascii=False),flush=True)
json.dump(dict(load=round(load,1),gpu=torch.cuda.get_device_name(0),torch=torch.__version__,res=res),open(out/'result.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
