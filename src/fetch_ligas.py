#!/usr/bin/env python3
"""Descarga de football-data.co.uk el calendario (fixtures.csv) y los partidos de LaLiga (SP1) y Premier (E0) de esta temporada y la anterior
y los guarda recortados en data/ligas/<código>_<temporada>.csv para la tabla de los últimos 11 de los hubs.
Uso: python3 src/fetch_ligas.py  (lo ejecuta cada día la tarea de las 12:27 antes de build.py)."""
import csv, datetime as dt, io, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIGAS = ["SP1", "E0"]
COLS = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "HC", "AC", "HY", "AY"]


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
            w.writerow(["Div", "Date", "Time", "HomeTeam", "AwayTeam"])
            for r in rows:
                w.writerow([r.get(k, "") for k in ("Div", "Date", "Time", "HomeTeam", "AwayTeam")])
        print(f"Calendario: {len(rows)} partidos")
    except Exception as ex:
        print(f"Calendario: no descargado ({ex})")
        fallos += 1
    sys.exit(1 if fallos == len(LIGAS) * 2 + 1 else 0)


if __name__ == "__main__":
    main()
