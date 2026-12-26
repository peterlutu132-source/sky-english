"""半小时快讯：抓公开 RSS 的标题和链接，写到 site/live.json。
只存标题、来源、时间、原文链接，不存正文；不经人工核实，页面上要说明。由 .github/workflows/live.yml 定时运行。"""
import json,re,sys,time,difflib,urllib.request
import xml.etree.ElementTree as ET
from datetime import timezone
from email.utils import parsedate_to_datetime
OUT=sys.argv[1] if len(sys.argv)>1 else 'site/live.json';UA='SKYPower-RSS/1.0 (+https://github.com/peterlutu132-source/sky-english)'
FEEDS=[('Odaily','https://rss.odaily.news/rss/newsflash','odaily.news',14),('华尔街见闻','https://dedicated.wallstreetcn.com/rss.xml','wallstreetcn.com',14),('中新财经','https://www.chinanews.com.cn/rss/finance.xml','chinanews.com.cn',8)]
CAT=[('加密',r'比特币|以太坊|BTC|ETH|SOL|加密|币安|Binance|Coinbase|OKX|Bybit|稳定币|USDT|USDC|(?<!产业)链上|代币|交易所|DeFi|区块链|矿工|矿企|钱包|虚拟资产|数字资产|巨鲸|Hyperliquid|Tether'),
('宏观',r'美联储|央行|降息|加息|利率|通胀|CPI|PCE|GDP|非农|失业|国债|美元指数|美元走|日元|越南盾|人民币汇率|汇率|关税|财政部|SEC|CFTC|监管|证监会'),
('市场',r'黄金|金价|白银|原油|油价|美股|A股|港股|越南|纳斯达克|标普|道指|沪指|股市|股价|IPO|上市|ETF|基金|期货|财报|市值|英伟达|特斯拉|半导体|芯片'),
('地缘',r'伊朗|以色列|俄罗斯|乌克兰|霍尔木兹|中东|停火|制裁|油轮|战争|袭击|军')]
BAD=r'空投|抽奖|瓜分|报名|邀请|返佣|福利|优惠|Meme|MEME|涨幅榜|喊单|目标价|稳赚|暴富|早餐FM|直播|一图读懂|白毛股神|将上线|上线.{0,12}永续|广告|丨|｜'
def get(u):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=25) as r:return r.read(3_000_000)
        except Exception:
            if k==2:raise
            time.sleep(6)
def clean(t):return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',t or '')).strip()
def main():
    now=time.time();new=[];st={}
    for name,url,dom,cap in FEEDS:
        try:
            n=0
            for it in ET.fromstring(get(url).strip()).iter('item'):
                t,l=clean(it.findtext('title')),clean(it.findtext('link'))
                m=re.match(r'https?://([^/]+)/',l)
                if not m or not (m[1]==dom or m[1].endswith('.'+dom)) or not 8<=len(t)<=90:continue
                try:
                    d=parsedate_to_datetime(it.findtext('pubDate'));ts=(d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()
                except Exception:continue
                c=next((c for c,p in CAT if re.search(p,t)),None)
                if not c or re.search(BAD,t) or ts>now+900 or now-ts>24*3600:continue
                new.append({'t':t,'u':re.sub('^http:','https:',l),'s':name,'c':c,'at':int(ts)});n+=1
                if n>=cap:break
            st[name]=n
        except Exception as e:st[name]=-1;print(name,type(e).__name__,e,file=sys.stderr)
    try:old=json.load(open(OUT))
    except Exception:old={'items':[]}
    if all(v<0 for v in st.values()):sys.exit('所有来源都失败，保留旧内容')
    items=[]
    for x in sorted(new+old['items'],key=lambda x:-x['at']):
        if now-x['at']>24*3600 or any(x['u']==y['u'] or difflib.SequenceMatcher(None,x['t'],y['t']).ratio()>.62 for y in items):continue
        items.append(x)
    d={'at':int(now),'src':st,'items':items[:40]}
    json.dump(d,open(OUT,'w'),ensure_ascii=False,separators=(',',':'));print(st,len(d['items']))
if __name__=='__main__':main()
