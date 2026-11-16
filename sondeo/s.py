import urllib.request, urllib.parse, json, re
NAV={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"application/json, text/html, */*"}
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=NAV),timeout=30);b=r.read().decode("utf-8","replace");print("OK",r.status,u,len(b));return b
    except urllib.error.HTTPError as e: print("ERR",e.code,u);return ""
    except Exception as e: print("EXC",u,e);return ""
for i in ["t2hIcyupSt","dssO0cOpPU","PNEAp0I5yn"]:
    m=json.loads(g("https://api.manifold.markets/v0/market/"+i))
    print(" MF",m["question"],m.get("closeTime"),m.get("uniqueBettorCount"))
    for a in m.get("answers",[]): print("    ",a.get("text"),round(a.get("probability",0)*100,1))
b=g("https://www.politico.eu/wp-json/politico/v1/poll-of-polls/ES-parliament")
d=json.loads(b);print(type(d), list(d.keys())[:20] if isinstance(d,dict) else len(d))
def show(x,dep=0,k=""):
    if dep>3: return
    if isinstance(x,dict):
        for kk,v in list(x.items())[:12]:
            print("  "*dep+kk, type(v).__name__, (str(v)[:150] if not isinstance(v,(dict,list)) else len(v)))
            show(v,dep+1)
    elif isinstance(x,list) and x:
        print("  "*dep+"[0]:"); show(x[0],dep+1)
        print("  "*dep+"[-1]:", str(x[-1])[:400])
show(d)
b=g("https://www.oddsportal.com/politics/")
print(sorted(set(re.findall(r'href="(/politics/[^"]*spain[^"]*)"',b,re.I)))[:20])
print(sorted(set(re.findall(r'/politics/[a-z0-9\-/]*spa[a-z0-9\-/]*',b,re.I)))[:20])
b=g("https://www.oddsportal.com/politics/spain/")
print(re.findall(r'(?i)(spain[^<"]{0,80})',b)[:15])
b=g("https://electionbettingodds.com/")
print(sorted(set(re.findall(r'href="([^"]*(?:spain|Spain)[^"]*)"',b))))
b=g("https://sports.bwin.es/es/sports/pol%C3%ADtica-102");print(b[:500])
