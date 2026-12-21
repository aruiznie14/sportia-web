"""Hubs de competición (/pronosticos/<liga>/). Picks de esa competición del histórico y, si existe
data/ligas/<codigo>.csv (formato de football-data.co.uk), la tabla de los últimos 11 de cada equipo en casa y fuera."""
import csv, datetime as dt, os

HUBS = [
    {"slug": "laliga", "comp": "LaLiga", "nombre": "LaLiga", "fd": "SP1",
     "kw": "pronósticos LaLiga", "guia": ("mas-menos-goles", "más/menos goles")},
    {"slug": "premier-league", "comp": "Premier League", "nombre": "Premier League", "fd": "E0",
     "kw": "pronósticos Premier League", "guia": ("ambos-marcan", "ambos marcan")},
    {"slug": "champions-league", "comp": "Champions League", "nombre": "Champions League", "fd": None,
     "kw": "pronósticos Champions League", "guia": ("handicap-asiatico", "hándicap asiático")},
]


# Nombres de football-data.co.uk → nombre corto habitual en España (Guía de redacción).
NOMBRES = {"Alaves": "Alavés", "Ath Bilbao": "Athletic", "Ath Madrid": "Atlético", "Espanol": "Espanyol", "Sociedad": "Real Sociedad",
           "Vallecano": "Rayo Vallecano", "La Coruna": "Deportivo", "Malaga": "Málaga", "Santander": "Racing", "Leganes": "Leganés",
           "Cadiz": "Cádiz", "Almeria": "Almería", "Man City": "Manchester City", "Man United": "Manchester United",
           "Nott'm Forest": "Nottingham Forest", "Hull": "Hull City", "Ipswich": "Ipswich Town", "Leeds": "Leeds United",
           "Newcastle": "Newcastle United", "Coventry": "Coventry City"}


def _fecha(s):
    for f in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def partidos(root, code):
    """Todos los partidos jugados de data/ligas/<code>*.csv, ordenados por fecha."""
    d = os.path.join(root, "data", "ligas")
    if not code or not os.path.isdir(d):
        return []
    out = []
    for fn in sorted(os.listdir(d)):
        if not (fn.startswith(code + "_") or fn == code + ".csv"):
            continue
        for r in csv.DictReader(open(os.path.join(d, fn), encoding="utf-8-sig")):
            f = _fecha(r.get("Date", ""))
            if not f or r.get("FTHG", "") == "" or r.get("FTAG", "") == "":
                continue
            out.append({"f": f, "h": NOMBRES.get(r["HomeTeam"], r["HomeTeam"]), "a": NOMBRES.get(r["AwayTeam"], r["AwayTeam"]), "hg": int(r["FTHG"]), "ag": int(r["FTAG"]),
                        **{k.lower(): int(r[k]) for k in ("HC", "AC", "HY", "AY") if (r.get(k) or "").isdigit()}})
    out.sort(key=lambda m: m["f"])
    return out


def tabla_equipos(ms, temporada_desde):
    """Por cada equipo de la temporada actual: últimos 11 en casa (como local) y fuera (como visitante)."""
    equipos = sorted({m["h"] for m in ms if m["f"] >= temporada_desde} | {m["a"] for m in ms if m["f"] >= temporada_desde})
    filas = {}
    for t in equipos:
        for lado in ("casa", "fuera"):
            mm = [m for m in ms if (m["h"] if lado == "casa" else m["a"]) == t][-11:]
            if not mm:
                continue
            gf = [m["hg"] if lado == "casa" else m["ag"] for m in mm]
            gc = [m["ag"] if lado == "casa" else m["hg"] for m in mm]
            v = sum(a > b for a, b in zip(gf, gc)); e_ = sum(a == b for a, b in zip(gf, gc))
            filas.setdefault(t, {})[lado] = {"n": len(mm), "v": v, "e": e_, "d": len(mm) - v - e_,
                                             "gf": sum(gf) / len(mm), "gc": sum(gc) / len(mm),
                                             "o25": sum(a + b >= 3 for a, b in zip(gf, gc)),
                                             "btts": sum(a > 0 and b > 0 for a, b in zip(gf, gc))}
    return filas
