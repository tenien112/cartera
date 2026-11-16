import urllib.request, urllib.parse, json
NAV={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"application/json, text/html, */*"}
def g(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=NAV),timeout=30).read())
vis=set()
for q in ["spain general election","spain election winner","next prime minister of spain","spain most seats","feijoo","sanchez"]:
  for e in g("https://gamma-api.polymarket.com/public-search?q="+urllib.parse.quote(q)).get("events",[]):
    if e["slug"] in vis or e.get("closed"): continue
    vis.add(e["slug"])
    if "spain" not in e["slug"] and "spanish" not in e["slug"]: continue
    print("EV",e["slug"],"|",e.get("title"),"| vol",e.get("volume"))
    for m in e.get("markets",[]):
      if m.get("closed"):continue
      print("   ",m.get("groupItemTitle") or m.get("question"),m.get("outcomePrices"),m.get("lastTradePrice"))
