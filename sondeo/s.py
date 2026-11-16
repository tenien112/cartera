import urllib.request, json, re
NAV={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"application/json, text/html, */*"}
def g(u,h=NAV):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=30);b=r.read().decode("utf-8","replace");print("OK",r.status,u,len(b));return b
    except urllib.error.HTTPError as e:
        print("ERR",e.code,u,e.read()[:300]);return ""
    except Exception as e: print("EXC",u,e);return ""
b=g("https://gamma-api.polymarket.com/events?limit=2");print(b[:200])
b=g("https://gamma-api.polymarket.com/public-search?q=spain");
try:
  for e in json.loads(b).get("events",[])[:15]: print(" PM",e.get("slug"),e.get("closed"))
except Exception as x: print(x)
b=g("https://gamma-api.polymarket.com/events?closed=false&limit=50&tag_slug=spain")
b=g("https://api.smarkets.com/v3/events/?type_domain=politics&state=upcoming&limit=200")
try:
  for e in json.loads(b).get("events",[]): print(" SM",e["id"],e["name"],e.get("full_slug"))
except Exception as x: print(x)
b=g("https://api.smarkets.com/v3/events/?type_domain=politics&state=new&limit=200")
try:
  for e in json.loads(b).get("events",[]): print(" SMn",e["id"],e["name"])
except Exception as x: print(x)
b=g("https://www.oddschecker.com/politics/european-politics/spanish-politics")
b=g("https://api.elections.kalshi.com/trade-api/v2/events?limit=200&status=open&with_nested_markets=false")
try:
  for e in json.loads(b).get("events",[]):
    if re.search("spain|spanish",json.dumps(e).lower()): print(" KA",e.get("event_ticker"),e.get("title"))
except Exception as x: print(x)
for u in ["https://www.betfair.com/sport/politics","https://www.paddypower.com/politics","https://www.codere.es/apuestas/politica","https://sports.williamhill.com/betting/en-gb/politics"]: g(u)
