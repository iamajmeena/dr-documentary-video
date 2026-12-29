# who says it, and when:  python find_phrase.py "opus.{0,3}5.{0,3}6"   reads words/*.json, prints file, from, to, text
import re,json,glob,os,sys
sys.stdout.reconfigure(encoding='utf8');R=re.compile(sys.argv[1],re.I)
for p in sorted(glob.glob('words/*.json')):
    W=json.load(open(p,encoding='utf8'));s='';at=[]
    for i,w in enumerate(W):at+=[i]*(len(w[2])+1);s+=w[2]+' '
    for m in R.finditer(s):
        a,b=W[at[m.start()]],W[at[m.end()-1]];print(f"{os.path.basename(p)[:-5]:28} {a[0]:7.2f} {b[1]:7.2f}  {m.group(0)}")
