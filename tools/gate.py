"""时间关卡：iPhone 快捷指令打开/关闭 App 时来报到，SKY Power 上报学习和锻炼分钟数。
只存分钟数，不存任何聊天、内容或账号信息。只监听本机，由 Caddy 转发。"""
import json,os,re,sys,time,hashlib,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlsplit,parse_qs
D=os.environ.get('STATE_DIRECTORY','/tmp/gate');PORT=int(os.environ.get('PORT','8791'));L=threading.Lock();MAXU=20
RULE={'learn':30,'body':10,'base':30,'max':90,'free':90,'per':5}
LIM={'learn':(0,240),'body':(0,60),'base':(5,180),'max':(5,300),'free':(0,480),'per':(0,30)}
path=lambda k:os.path.join(D,hashlib.sha256(k.encode()).hexdigest()+'.json')
def load(k,new=False):
    try:return json.load(open(path(k)))
    except FileNotFoundError:
        if not new or len([f for f in os.listdir(D) if f.endswith('.json')])>=MAXU:return None
        return {'tz':420,'rules':dict(RULE),'days':{},'open':{},'seen':{}}
def store(k,s):
    for d in sorted(s['days'])[:-40]:del s['days'][d]
    p=path(k);t=p+'.tmp';json.dump(s,open(t,'w'));os.replace(t,p)
dayof=lambda s,t:time.strftime('%Y-%m-%d',time.gmtime(t+s['tz']*60))
def rec(s,d):return s['days'].setdefault(d,{'learn':0,'body':0,'g':0,'s':0})
def end(s,a,now,cap):
    t=s['open'].pop(a,None)
    if t and now>t:rec(s,dayof(s,t))[a]+=min(now-t,cap*60)
def view(s,now):
    d=dayof(s,now);r=rec(s,d);R=s['rules'];ok=r['learn']>=R['learn'] and r['body']>=R['body']
    allow=min(R['max'],R['base']+r['learn']-R['learn']) if ok else 0;u={}
    for a in 'gs':
        o=s['open'].get(a);u[a]=int((r[a]+(max(0,min(now-o,3600)) if o and dayof(s,o)==d else 0))//60)
    pen=max(0,u['s']-R['free'])//10*R['per']+(max(0,u['g']-allow)//10*R['per'] if ok else 0)
    return {'day':d,'learn':r['learn'],'body':r['body'],'use':u,'ok':ok,'allow':allow,'left':max(0,allow-u['g']),'pen':min(60,pen),'rules':R,'seen':s['seen']}
def opened(s,a,now):
    end(s,a,now,10);v=view(s,now);R=v['rules'];s['seen'][a+'o']=int(now)
    if a=='g':
        if not v['ok']:
            n=[f"再学习 {R['learn']-v['learn']} 分钟"]*(v['learn']<R['learn'])+[f"再锻炼 {R['body']-v['body']} 分钟"]*(v['body']<R['body'])
            return '还不能用：'+'，'.join(n)
        if v['left']<=0:return f"今天的 {v['allow']} 分钟用完了"+('，再学习几分钟就能多用几分钟' if v['allow']<R['max'] else '，明天再来')
        s['open'][a]=now;return f"OK 还能用 {v['left']} 分钟"
    s['open'][a]=now;m=v['use']['s']
    if m>=R['free']:return f"今天已用 {m} 分钟，扣了 {v['pen']} 分，再用每 10 分钟扣 {R['per']} 分"
    return f"OK 免扣分还剩 {R['free']-m} 分钟"
class H(BaseHTTPRequestHandler):
    timeout=10
    def log_message(self,*a):pass
    def out(self,c,b,t='text/plain'):
        b=b.encode();self.send_response(c)
        for k,v in(('Content-Type',t+'; charset=utf-8'),('Content-Length',str(len(b))),('Access-Control-Allow-Origin','*'),('Cache-Control','no-store')):self.send_header(k,v)
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlsplit(self.path);q=parse_qs(u.query);k=q.get('k',[''])[0];a=q.get('a',[''])[0]
        if u.path=='/ping':return self.out(200,'OK')
        if u.path not in('/o','/c') or a not in('g','s') or not re.fullmatch('[a-z0-9]{24}',k):return self.out(404,'404')
        with L:
            s=load(k)
            if not s:return self.out(404,'OK 还没连接')
            now=time.time()
            if u.path=='/o':m=opened(s,a,now)
            else:s['seen'][a+'c']=int(now);end(s,a,now,60);m='OK'
            store(k,s)
        self.out(200,m)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'));assert self.path=='/s' and 0<n<2000
            j=json.loads(self.rfile.read(n));k=j['k'];assert re.fullmatch('[a-z0-9]{24}',k)
            tz=int(j['tz']);assert -720<=tz<=840;le=max(0,min(1440,int(j['learn'])));bo=max(0,min(600,int(j['body'])))
            ru={x:max(LIM[x][0],min(LIM[x][1],int(j['rules'][x]))) for x in RULE}
        except Exception:return self.out(400,'400')
        with L:
            s=load(k,True)
            if not s:return self.out(403,'403')
            s['tz']=tz;s['rules']=ru;now=time.time();d=dayof(s,now)
            if j.get('day')==d:r=rec(s,d);r['learn']=max(r['learn'],le);r['body']=max(r['body'],bo)
            v=view(s,now);store(k,s)
        self.out(200,json.dumps(v,ensure_ascii=False),'application/json')
if __name__=='__main__':
    os.makedirs(D,exist_ok=True);ThreadingHTTPServer(('127.0.0.1',PORT),H).serve_forever()
