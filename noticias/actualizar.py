#!/usr/bin/env python3
"""BOLSA-LORENZITO · NOTICIAS. Recoge noticias de bolsa y mercados (XTB, IG, Investing.com, Expansión, Cinco Días, Bolsamanía).
IG España lleva desde julio de 2026 sin publicar noticias en abierto: sus artículos solo entran si son de los últimos 4 días
y las guarda en noticias/noticias.json para el botón NOTICIAS de la app. Solo librería estándar."""
import json, re, html, os, sys, time, urllib.request
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "noticias.json")
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36",
      "Accept-Language": "es-ES,es;q=0.9"}
try:
    from zoneinfo import ZoneInfo
    MADRID = ZoneInfo("Europe/Madrid")
except Exception:
    MADRID = timezone(timedelta(hours=1))
AHORA = datetime.now(timezone.utc)


def baja(url, t=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=t) as r:
        return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")


def limpia(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


# ---------- Investing.com, Expansión, Cinco Días, Bolsamanía (RSS) ----------
RSS = [("Investing", "https://es.investing.com/rss/news_356.rss", "Bolsa"),
             ("Investing", "https://es.investing.com/rss/news_25.rss", "Bolsa"),
             ("Investing", "https://es.investing.com/rss/news_1.rss", "Divisas"),
             ("Investing", "https://es.investing.com/rss/news_11.rss", "Materias primas"),
             ("Investing", "https://es.investing.com/rss/news_95.rss", "Indicadores"),
             ("Investing", "https://es.investing.com/rss/news_14.rss", "Economía"),
       ("Expansión", "https://e00-expansion.uecdn.es/rss/mercados.xml", "Mercados"),
       ("Bolsamanía", "https://www.bolsamania.com/rss/noticias/mercados.xml", "Mercados")]


def rss():
    out = []
    for fuente, url, sec in RSS:
        try:
            raiz = ET.fromstring(baja(url).encode("utf-8"))
        except Exception as e:
            print(fuente, url, e, file=sys.stderr); continue
        for it in raiz.iter("item"):
            tit = limpia(it.findtext("title"))
            enl = (it.findtext("link") or "").strip()
            f = it.findtext("pubDate") or ""
            try:
                d = parsedate_to_datetime(f)
                if d.tzinfo is None:
                    d = d.replace(tzinfo=timezone.utc)
            except Exception:
                try:
                    d = datetime.strptime(f.strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                except Exception:
                    d = None
            if d and d > AHORA + timedelta(minutes=5):      # hora de Madrid marcada como UTC
                d = min(d - timedelta(hours=1), AHORA)
            if tit and enl:
                out.append({"t": tit, "u": enl, "f": fuente, "s": sec, "d": d})
    return out


# ---------- XTB (página de noticias, sin RSS) ----------
def xtb():
    out = []
    for pag in ("", "?page=2"):
        try:
            h = baja("https://www.xtb.com/es/analisis-de-mercado/noticias" + pag)
        except Exception as e:
            print("XTB", e, file=sys.stderr); continue
        for m in re.finditer(r'<a[^>]+href="((?:https://www\.xtb\.com)?/es/analisis-de-mercado/(?!noticias|comentarios|calendario|analisis-tecnico)[a-z0-9-]{12,})"[^>]*>(.*?)</a>', h, re.S):
            url, txt = m.group(1), limpia(m.group(2))
            if url.startswith("/"):
                url = "https://www.xtb.com" + url
            txt = re.sub(r"\s*\bHot\s*$", "", txt)
            hora = re.search(r"(\d{1,2}):(\d{2})\s*$", txt)
            tit = re.sub(r"\s*·?\s*\d{1,2}:\d{2}\s*$", "", txt)
            tit = re.sub(r"(\s*,?\s*(Noticias (sobre|de)( [^\s,·]+)?|Informes econ[oó]micos|An[aá]lisis t[eé]cnico|Comentarios?|Hot))+\s*[·,]?\s*$", "", tit).strip(" ·,")
            tit = re.sub(r"^Hot\s+", "", tit)
            if len(tit) < 15:
                continue
            d = None
            if hora:
                hm = AHORA.astimezone(MADRID).replace(hour=int(hora.group(1)), minute=int(hora.group(2)), second=0, microsecond=0)
                if hm > AHORA.astimezone(MADRID) + timedelta(minutes=5):
                    hm -= timedelta(days=1)          # hora de ayer
                d = hm.astimezone(timezone.utc)
            out.append({"t": tit, "u": url, "f": "XTB", "s": "", "d": d})
    return out


# ---------- IG (páginas de noticias, sin RSS) ----------
IG_PAGS = ["https://www.ig.com/es/ideas-de-trading-y-noticias", "https://www.ig.com/es/analisis-de-mercado",
           "https://www.ig.com/es/noticias-acciones", "https://www.ig.com/es/noticias-forex",
           "https://www.ig.com/es/noticias-indices", "https://www.ig.com/latam/ideas-de-trading-y-noticias",
           "https://www.ig.com/es/ideas-de-trading-y-noticias/noticias-del-dia"]


def ig():
    out = []
    for pag in IG_PAGS:
        try:
            h = baja(pag)
        except Exception as e:
            print("IG", pag, e, file=sys.stderr); continue
        for m in re.finditer(r'<a[^>]+href="((?:https://www\.ig\.com)?/(?:es|latam)/(?:noticias|estrategias|ideas)[a-z-]*/[a-z0-9-]+-\d{5,7})"[^>]*>(.*?)</a>', h, re.S):
            url, txt = m.group(1), limpia(m.group(2))
            if url.startswith("/"):
                url = "https://www.ig.com" + url
            d = None
            fm = re.search(r"(20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4})", h[m.end():m.end() + 600])
            if fm:
                try:
                    d = datetime.strptime(fm.group(1), "%Y-%m-%dT%H:%M:%S%z").astimezone(timezone.utc)
                except Exception:
                    pass
            txt = re.sub(r"\s*20\d\d-\d\d-\d\dT[\d:+-]+.*$", "", txt).strip(" -")
            if len(txt) >= 15:
                out.append({"t": txt, "u": url, "f": "IG", "s": "", "d": d})
    return out


# ---------- Etiquetas: mercado, sube/baja, alerta ----------
MERCADOS = [("Oro", r"\boro\b|\bgold\b|xau"), ("Plata", r"\bplata\b|silver|xag"), ("Platino", r"platino"),
            ("Paladio", r"paladio"), ("Cobre", r"\bcobre\b"), ("Petróleo", r"petr[oó]leo|crudo|\bbrent\b|\bwti\b|\bopep"),
            ("Gas", r"gas natural"), ("Bitcoin", r"bitcoin|\bbtc\b"), ("Ethereum", r"ethereum|\beth\b"),
            ("Cripto", r"cripto"), ("EUR/USD", r"eur/?usd|euro[- ]d[oó]lar"), ("EUR/GBP", r"eur/?gbp"),
            ("GBP/USD", r"gbp/?usd|\blibra\b"), ("USD/JPY", r"usd/?jpy|\byen\b"), ("EUR/JPY", r"eur/?jpy"),
            ("USD/CHF", r"usd/?chf|franco suizo"), ("Dólar", r"\bd[oó]lar\b"), ("Euro", r"\beuro\b"),
            ("IBEX 35", r"ibex"), ("DAX", r"\bdax\b"), ("Euro Stoxx", r"stoxx"), ("S&P 500", r"s&p ?500|sp500"),
            ("Nasdaq", r"nasdaq"), ("Dow Jones", r"dow jones|\bdow\b"), ("Wall Street", r"wall street"),
            ("Nikkei", r"nikkei"), ("Fed", r"\bfed\b|reserva federal|powell"), ("BCE", r"\bbce\b|lagarde"),
            ("Nvidia", r"nvidia"), ("Santander", r"santander"), ("Tesla", r"tesla"), ("Apple", r"\bapple\b")]
SUBE = r"\bsub(e|en|ida|idas)\b|ascien|repunt|dispar|escal|avanz|gana|alza|rebot|m[aá]ximos|r[eé]cord|se recupera|al alza|impuls"
BAJA = r"\bbaj(a|an|ada|adas)\b|\bca(e|en|ída|ídas)\b|desplom|hund|retroce|pierd|m[ií]nimos|ventas|a la baja|recort|se deja|derrumb"
ALERTA = r"desplom|hund|dispar|r[eé]cord|m[aá]ximos hist|m[ií]nimos|p[aá]nico|alerta|giro|cambio de tendencia|rompe|ruptura|soporte|resistencia|volatilidad|urgente|sorprend|derrumb|[uú]ltima hora"


def etiqueta(n):
    t = n["t"].lower()
    n["m"] = [nom for nom, rx in MERCADOS if re.search(rx, t)][:4]
    s, b = re.search(SUBE, t), re.search(BAJA, t)
    n["dir"] = "sube" if s and not b else "baja" if b and not s else ""
    pct = re.search(r"(\d{1,2})(?:[.,]\d+)? ?%", t)
    n["a"] = 1 if re.search(ALERTA, t) or (pct and int(pct.group(1)) >= 2) else 0
    return n


def main():
    todas, cuenta = [], {}
    for nombre, fn in (("XTB", xtb), ("IG", ig), ("RSS", rss)):
        try:
            l = fn()
        except Exception as e:
            print(nombre, "falló:", e, file=sys.stderr); l = []
        todas += l
    for n in todas:
        cuenta[n["f"]] = cuenta.get(n["f"], 0) + 1
    print("Recogidas:", cuenta)
    vistas, lista = set(), []
    for n in todas:
        clave = re.sub(r"\W+", "", n["t"].lower())[:70]
        if n["u"] in vistas or clave in vistas:
            continue
        vistas.update([n["u"], clave])
        if n["d"] and n["d"] < AHORA - timedelta(days=4):
            continue
        lista.append(etiqueta(n))
    # Sin fecha (raro): se colocan como recientes de su fuente
    lista.sort(key=lambda n: n["d"] or AHORA, reverse=True)
    for n in lista:
        n["d"] = (n["d"] or AHORA).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lista = lista[:250]
    anterior = {}
    try:
        anterior = json.load(open(SALIDA, encoding="utf-8"))
    except Exception:
        pass
    if not lista and anterior.get("n"):
        print("Ninguna fuente respondió: dejo las noticias anteriores"); return
    json.dump({"act": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"), "fuentes": cuenta, "n": lista},
              open(SALIDA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("Guardadas", len(lista))


if __name__ == "__main__":
    main()
