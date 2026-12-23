#!/usr/bin/env python3
"""Descarga de football-data.co.uk el calendario (fixtures.csv) y los partidos de LaLiga (SP1) y Premier (E0) de esta temporada y la anterior
y los guarda recortados en data/ligas/<código>_<temporada>.csv para la tabla de los últimos 11 de los hubs
y las cuotas de Bet365 y bwin de la comparativa de casas.
Uso: python3 src/fetch_ligas.py  (lo ejecuta cada día la tarea de las 12:27 antes de build.py)."""
import csv, datetime as dt, io, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIGAS = ["SP1", "E0"]
COLS = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "HC", "AC", "HY", "AY"]
# Cuotas 1X2 de cierre de Bet365, bwin, la media y la mejor del mercado: margen de cada casa en /casas-de-apuestas/.
CUOTAS = [f"{c}C{x}" for c in ("B365", "BW", "Avg", "Max") for x in "HDA"]
COLS += CUOTAS
FIX = ["Div", "Date", "Time", "HomeTeam", "AwayTeam"] + [f"{c}{x}" for c in ("B365", "BW", "Avg", "Max") for x in "HDA"]


def temporadas(hoy):
    y = hoy.year if hoy.month >= 7 else hoy.year - 1  # la temporada empieza en julio
    return [f"{(y - 1) % 100:02d}{y % 100:02d}", f"{y % 100:02d}{(y + 1) % 100:02d}"]


def main():
    out = os.path.join(ROOT, "data", "ligas")
    os.makedirs(out, exist_ok=True)
    fallos = 0
    for t in temporadas(dt.date.today()):
        for c in LIGAS:
            url = f"https://www.football-data.co.uk/mmz4281/{t}/{c}.csv"
            try:
                raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
                rows = [r for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace"))) if r.get("Date")]
                if not rows:
                    raise ValueError("sin partidos")
            except Exception as ex:  # la temporada nueva puede no existir aún: se mantiene el archivo anterior
                print(f"{c} {t}: no descargado ({ex})")
                fallos += 1
                continue
            with open(os.path.join(out, f"{c}_{t}.csv"), "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(COLS)
                for r in rows:
                    w.writerow([r.get(k, "") for k in COLS])
            print(f"{c} {t}: {len(rows)} partidos")
    # Calendario de próximos partidos (para las previas)
    try:
        raw = urllib.request.urlopen(urllib.request.Request("https://www.football-data.co.uk/fixtures.csv", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        rows = [r for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace"))) if r.get("Div") in LIGAS]
        with open(os.path.join(out, "fixtures.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(FIX)
            for r in rows:
                w.writerow([r.get(k, "") for k in FIX])
        print(f"Calendario: {len(rows)} partidos")
    except Exception as ex:
        print(f"Calendario: no descargado ({ex})")
        fallos += 1
    # Calendario de ESPN para las previas: football-data.co.uk publica fixtures.csv solo con 2-3 días y tarde
    # (en Navidad no traía la jornada del 26-12). ESPN tiene el calendario completo.
    try:
        n = calendario_espn(out)
        print(f"Calendario ESPN: {n} partidos")
    except Exception as ex:
        print(f"Calendario ESPN: no descargado ({ex})")
    sys.exit(1 if fallos == len(LIGAS) * 2 + 1 else 0)


ESPN = {"SP1": "esp.1", "E0": "eng.1"}


def calendario_espn(out, dias=4):
    """Guarda data/ligas/calendario_espn.csv: Div, inicio en UTC (ISO), local y visitante con el nombre de ESPN."""
    import json
    filas = []
    hoy = dt.datetime.now(dt.timezone.utc).date()
    for div, lg in ESPN.items():
        for i in range(dias + 1):
            d = (hoy + dt.timedelta(days=i)).strftime("%Y%m%d")
            url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/scoreboard?dates={d}"
            data = None
            for _ in range(3):  # ESPN a veces devuelve una respuesta vacía: se reintenta
                try:
                    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
                    break
                except Exception:
                    data = None
            for ev in (data or {}).get("events", []):
                c = ev["competitions"][0]
                t = {x["homeAway"]: x["team"]["displayName"] for x in c["competitors"]}
                if c["status"]["type"].get("state") == "pre" and t.get("home") and t.get("away"):
                    filas.append([div, ev["date"], t["home"], t["away"]])
    with open(os.path.join(out, "calendario_espn.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Div", "Inicio", "Local", "Visitante"])
        w.writerows(sorted(set(map(tuple, filas))))
    return len(filas)


if __name__ == "__main__":
    main()
