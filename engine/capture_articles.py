# real article pages: finds the shared phrase in the headline, saves a sharp picture of the page and where the phrase sits
import asyncio,json,re,sys
from playwright.async_api import async_playwright
U=json.load(open(sys.argv[1]))      # {"short name": "https://..."}
PH=sys.argv[2] if len(sys.argv)>2 else 'video editors'      # python capture_articles.py urls.json "the shared phrase"
JS='''()=>{const re=new RegExp(__PH__,'i');let best=null;for(const h of document.querySelectorAll('h1,h2')){const w=document.createTreeWalker(h,4);let ns=[],s='';while(w.nextNode()){ns.push([w.currentNode,s.length]);s+=w.currentNode.data}
const m=re.exec(s);if(!m||!h.getBoundingClientRect().width)continue;const at=p=>{for(let i=ns.length-1;i>=0;i--)if(ns[i][1]<=p)return[ns[i][0],p-ns[i][1]]};const r=document.createRange();r.setStart(...at(m.index));r.setEnd(...at(m.index+m[0].length));
const q=[...r.getClientRects()].map(b=>[b.x+scrollX,b.y+scrollY,b.width,b.height]);const H=h.getBoundingClientRect();const f=parseFloat(getComputedStyle(h).fontSize);if(!best||f>best.f)best={f,q,t:s,h:[H.x+scrollX,H.y+scrollY,H.width,H.height]}}return best}'''.replace('__PH__',json.dumps(re.escape(PH)))
async def one(b,k,u,sem):
    async with sem:
        c=await b.new_context(viewport={'width':1280,'height':1400},device_scale_factor=2.5);p=await c.new_page()
        try:
            r=await p.goto(u,timeout=30000,wait_until='domcontentloaded');await p.wait_for_timeout(3500)
            await p.add_style_tag(content='[class*=cookie i],[id*=cookie i],[class*=consent i],[id*=consent i],[class*=popup i],[class*=modal i],[id*=onetrust i]{display:none!important}*{animation:none!important;transition:none!important}')
            await p.wait_for_timeout(400);d=await p.evaluate(JS);vw=1280
            for w2 in (1500,1700,1100,1900,960):          # the phrase must stand on one line
                if not d or len(d['q'])==1:break
                vw=w2;await p.set_viewport_size({'width':vw,'height':1400});await p.wait_for_timeout(700);d=await p.evaluate(JS)
            y0=max(0,d['q'][0][1]-700) if d else 0
            if d:d['q']=[[a,b-y0,w,h] for a,b,w,h in d['q']];d['vw']=vw
            await p.evaluate(f'scrollTo(0,{y0})');await p.screenshot(path=f'{k}.png',clip=dict(x=0,y=y0,width=vw,height=1900),full_page=True)
            await c.close();return k,dict(url=u,status=r.status,**(d or {}))
        except Exception as e:await c.close();return k,dict(url=u,err=str(e)[:90])
async def main():
    async with async_playwright() as pw:
        try:b=await pw.chromium.launch(channel='chrome')
        except Exception:b=await pw.chromium.launch()
        sem=asyncio.Semaphore(6);R=json.load(open('pages.json')) if __import__('os').path.exists('pages.json') else {};R.update(await asyncio.gather(*[one(b,k,u,sem) for k,u in U.items()]));json.dump(R,open('pages.json','w'),indent=1)
        for k,v in [(k,R[k]) for k in U]:print(k,v.get('status'),v.get('err',''),(v.get('t')or'NO PHRASE')[:90],v.get('q'),v.get('f'))
asyncio.run(main())
