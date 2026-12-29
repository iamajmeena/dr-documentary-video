# word times of every file given:  python words.py hi voice.wav  |  python words.py en clips/*.mp4   -> words/<name>.json
import sys,os,site,json,glob
sys.stdout.reconfigure(encoding='utf8')
if os.name=='nt':                      # Windows: the CUDA libraries of faster-whisper must be added by hand
    for r in site.getsitepackages():
        for n in('cublas','cudnn'):
            d=os.path.join(r,'nvidia',n,'bin')
            if os.path.isdir(d):os.add_dll_directory(d);os.environ['PATH']=d+os.pathsep+os.environ['PATH']
from faster_whisper import WhisperModel
def model():
    try:return WhisperModel('large-v3-turbo',device='cuda',compute_type='int8_float16')
    except Exception:return WhisperModel('large-v3-turbo',device='cpu',compute_type='int8')
if __name__=='__main__':
    m=model();os.makedirs('words',exist_ok=True)
    for p in [q for a in sys.argv[2:] for q in sorted(glob.glob(a))]:
        s,_=m.transcribe(p,language=sys.argv[1],word_timestamps=True,condition_on_previous_text=False)
        w=[(round(x.start,3),round(x.end,3),x.word.strip()) for k in s for x in k.words]
        json.dump(w,open('words/'+os.path.splitext(os.path.basename(p))[0]+'.json','w',encoding='utf8'),ensure_ascii=False);print(os.path.basename(p),len(w),'words:',' '.join(x[2] for x in w)[:110])
