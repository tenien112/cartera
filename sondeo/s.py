import urllib.request, urllib.parse, json, re
NAV={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"application/json, text/html, */*"}
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=NAV),timeout=30);b=r.read().decode("utf-8","replace");print("OK",r.status,u,len(b));return b
    except urllib.error.HTTPError as e: print("ERR",e.code,u);return ""
    except Exception as e: print("EXC",u,e);return ""
# Manifold
for q in ["spain election","spanish general election","feijoo","sanchez prime minister"]:
    b=g("https://api.manifold.markets/v0/search-markets?term="+urllib.parse.quote(q)+"&filter=open&limit=20")
    try:
        for m in json.loads(b): print(" MF",m.get("id"),m.get("question"),m.get("probability"),m.get("outcomeType"),m.get("volume"))
    except Exception as x: print(x)
# Metaculus
b=g("https://www.metaculus.com/api/posts/?search=spain%20election&statuses=open&limit=20")
try:
    for p in json.loads(b).get("results",[]): print(" MC",p.get("id"),p.get("title"))
except Exception as x: print(x)
# Politico poll of polls
for u in ["https://www.politico.eu/europe-poll-of-polls/national-parliament-voting-intention/spain/",
          "https://www.politico.eu/wp-json/politico/v1/poll-of-polls/ES-parliament",
          "https://filipvanlaenen.github.io/eopaod/es.csv",
          "https://storage.googleapis.com/asapop-website-20220812/_csv/es.csv",
          "https://electocracia.com/","https://www.electomania.es/","https://electionbettingodds.com/",
          "https://www.betfair.es/exchange/plus/es/pol%C3%ADtica-apuestas-2378961",
          "https://sports.bwin.es/es/sports/pol%C3%ADtica-102","https://www.bet365.es/","https://www.sportium.es/",
          "https://www.marca.com/apuestas/","https://www.oddsportal.com/politics/"]:
    b=g(u)
    if b and u.endswith(".csv"): print(b[:600])
