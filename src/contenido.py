"""Contenido que se recalcula en cada build (cada día con la tarea de las 12:27):
estadísticas de liga (football-data.co.uk), secciones extra de los hubs, de /pronosticos/,
del histórico y de Telegram. Todo sale de datos: si los datos cambian, el texto cambia con ellos."""
import datetime as dt

# Competiciones con logo en assets/img/lg/ (en el orden en que se enseñan).
COMPETICIONES = ["LaLiga", "Premier League", "Serie A", "Bundesliga", "Ligue 1", "Champions League", "Europa League",
                 "Conference League", "Copa del Rey", "LaLiga 2", "Championship", "League One", "Serie B", "2. Bundesliga",
                 "Ligue 2", "Liga Portugal", "Eredivisie", "FA Cup", "EFL Cup", "Coppa Italia", "DFB Pokal", "Coupe de France"]
N_COMPETICIONES = 79

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def pct(a, b):
    return a / b * 100 if b else 0.0


def temporada_de(f):
    """Fecha → inicio de su temporada (1 de julio)."""
    return dt.date(f.year if f.month >= 7 else f.year - 1, 7, 1)


def nombre_temporada(desde):
    return f"{desde.year}-{str(desde.year + 1)[2:]}"


# ---------------- estadísticas de liga ----------------
def liga_stats(ms):
    """Estadísticas de un conjunto de partidos (lista de dicts de hubs.partidos)."""
    n = len(ms)
    if not n:
        return None
    tot = [m["hg"] + m["ag"] for m in ms]
    con_c = [m for m in ms if "hc" in m and "ac" in m]
    con_t = [m for m in ms if "hy" in m and "ay" in m]
    return {"n": n, "goles": sum(tot) / n,
            "local": pct(sum(m["hg"] > m["ag"] for m in ms), n), "empate": pct(sum(m["hg"] == m["ag"] for m in ms), n),
            "visit": pct(sum(m["hg"] < m["ag"] for m in ms), n),
            "o05": pct(sum(t >= 1 for t in tot), n), "o15": pct(sum(t >= 2 for t in tot), n),
            "o25": pct(sum(t >= 3 for t in tot), n), "o35": pct(sum(t >= 4 for t in tot), n),
            "btts": pct(sum(m["hg"] > 0 and m["ag"] > 0 for m in ms), n),
            "local2": pct(sum(m["hg"] - m["ag"] >= 2 for m in ms), n),
            "local1": pct(sum(m["hg"] - m["ag"] == 1 for m in ms), n),
            "cero": pct(sum(m["hg"] == 0 or m["ag"] == 0 for m in ms), n),
            "corners": (sum(m["hc"] + m["ac"] for m in con_c) / len(con_c)) if con_c else None,
            "amarillas": (sum(m["hy"] + m["ay"] for m in con_t) / len(con_t)) if con_t else None}


def temporadas(ms, hoy):
    """(stats temporada actual, stats temporada pasada, inicio actual)."""
    act = temporada_de(hoy)
    prev = dt.date(act.year - 1, 7, 1)
    return (liga_stats([m for m in ms if m["f"] >= act]), liga_stats([m for m in ms if prev <= m["f"] < act]), act)


def equipos_temporada(ms, desde, minimo=5):
    """Por equipo, todos sus partidos de la temporada (casa y fuera)."""
    eq = {}
    for m in ms:
        if m["f"] < desde:
            continue
        for t, gf, gc in ((m["h"], m["hg"], m["ag"]), (m["a"], m["ag"], m["hg"])):
            x = eq.setdefault(t, {"n": 0, "gf": 0, "gc": 0, "o25": 0, "btts": 0, "cero": 0})
            x["n"] += 1; x["gf"] += gf; x["gc"] += gc
            x["o25"] += gf + gc >= 3; x["btts"] += gf > 0 and gc > 0; x["cero"] += gc == 0
    return {k: v for k, v in eq.items() if v["n"] >= minimo}


def _tabla(cab, filas):
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f'<div style="overflow-x:auto" class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _p(txt):
    return f'<p>{txt}</p>'


def _faq_html(faq, e):
    return "<h2>Preguntas frecuentes</h2><div class=\"faq\">" + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faq) + "</div>"


def faq_schema(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def _comp(a, b, fnum, mas="más", menos="menos", d=1):
    """«3,2 puntos más que» / «menos que» / «lo mismo que»."""
    dif = a - b
    if abs(dif) < 0.5:
        return "prácticamente lo mismo que"
    return f"{fnum(abs(dif), d)} puntos {mas if dif > 0 else menos} que"


# ---------------- hubs de competición ----------------
def hub_extra(h, ms, rows, done, hoy, fnum, e, fecha_larga):
    """Secciones extra del hub (después de las tablas de los últimos 11). Devuelve (html, faq)."""
    nombre = e(h["nombre"])
    cd = [r for r in done if r["competicion"] == h["comp"]]
    if h["slug"] == "champions-league":
        return _hub_champions(cd, fnum, e)
    act, prev, desde = temporadas(ms, hoy) if ms else (None, None, None)
    out, faq = [], []
    if ms:
        out.append("<h2>Cómo leer las tablas de los últimos 11</h2>")
        out.append(_p("Cada fila es un equipo en un escenario: la tabla «En casa» solo cuenta sus partidos como local y la tabla «Fuera», solo como visitante. "
                      "V-E-D son victorias, empates y derrotas; los goles van en media por partido."))
        out.append(_p("Para un pick de goles se leen dos filas a la vez: la del local en «En casa» y la del visitante en «Fuera». "
                      "Si los dos tienen «Más de 2,5» en 7 de 11 o más, el partido pasa el primer filtro del método. Si solo lo cumple uno, no hay pick."))
    if act:
        temp, temp_prev = nombre_temporada(desde), nombre_temporada(dt.date(desde.year - 1, 7, 1))
        filas = [["Partidos jugados", act["n"], prev["n"] if prev else "—"],
                 ["Goles por partido", fnum(act["goles"]), fnum(prev["goles"]) if prev else "—"],
                 ["Gana el local", f'{fnum(act["local"], 1)} %', f'{fnum(prev["local"], 1)} %' if prev else "—"],
                 ["Empate", f'{fnum(act["empate"], 1)} %', f'{fnum(prev["empate"], 1)} %' if prev else "—"],
                 ["Gana el visitante", f'{fnum(act["visit"], 1)} %', f'{fnum(prev["visit"], 1)} %' if prev else "—"],
                 ["Más de 1,5 goles", f'{fnum(act["o15"], 1)} %', f'{fnum(prev["o15"], 1)} %' if prev else "—"],
                 ["Más de 2,5 goles", f'{fnum(act["o25"], 1)} %', f'{fnum(prev["o25"], 1)} %' if prev else "—"],
                 ["Más de 3,5 goles", f'{fnum(act["o35"], 1)} %', f'{fnum(prev["o35"], 1)} %' if prev else "—"],
                 ["Ambos marcan", f'{fnum(act["btts"], 1)} %', f'{fnum(prev["btts"], 1)} %' if prev else "—"]]
        if act["corners"] is not None:
            filas.append(["Córners por partido", fnum(act["corners"], 1), fnum(prev["corners"], 1) if prev and prev["corners"] is not None else "—"])
        if act["amarillas"] is not None:
            filas.append(["Amarillas por partido", fnum(act["amarillas"], 1), fnum(prev["amarillas"], 1) if prev and prev["amarillas"] is not None else "—"])
        out.append(f"<h2>{nombre} {temp} en datos: {fnum(act['goles'])} goles por partido</h2>")
        out.append(_p(f"En los {act['n']} partidos de {nombre} de la temporada {temp} se marcan <b>{fnum(act['goles'])} goles por partido</b> y "
                      f"el {fnum(act['o25'], 1)} % acaba con más de 2,5. La tabla lo compara con la temporada {temp_prev} completa."))
        out.append(_tabla(["Dato", temp, temp_prev], filas))
        if prev:
            tend = ("más goles" if act["o25"] > prev["o25"] + 2 else "menos goles" if act["o25"] < prev["o25"] - 2 else "los mismos goles")
            out.append(_p(f"El «más de 2,5» va {_comp(act['o25'], prev['o25'], fnum)} la temporada pasada: "
                          + ("de momento es una liga con <b>" + tend + "</b> que la anterior. " if tend != "los mismos goles" else "de momento la liga marca <b>al mismo ritmo</b> que la anterior. ")
                          + (f"Faltan unos {prev['n'] - act['n']} partidos para acabar la temporada, así que cada jornada mueve estos porcentajes: los miramos como contexto, no como pick." if prev['n'] > act['n'] else "")))
        # factor campo
        out.append(f"<h2>El factor campo: el local gana el {fnum(act['local'], 1)} % de los partidos</h2>")
        out.append(_p(f"En {nombre} el local gana el <b>{fnum(act['local'], 1)} %</b> de los partidos, el visitante el {fnum(act['visit'], 1)} % y "
                      f"el {fnum(act['empate'], 1)} % acaba en empate. Por eso separamos siempre los últimos 11 en casa de los últimos 11 fuera: "
                      "mezclarlos esconde justo la diferencia que paga la cuota."))
        out.append(_p(f"El local gana por 2 o más goles en el {fnum(act['local2'], 1)} % de los partidos y por la mínima en el {fnum(act['local1'], 1)} %. "
                      f"Es el dato que decide entre una victoria simple y un <a href=\"/guias/handicap-asiatico/\">hándicap asiático</a> de −1."))
        # equipos
        eq = equipos_temporada(ms, desde)
        if len(eq) >= 6:
            por_g = sorted(eq.items(), key=lambda kv: (-(kv[1]["gf"] + kv[1]["gc"]) / kv[1]["n"], kv[0]))
            por_cero = sorted(eq.items(), key=lambda kv: (-kv[1]["cero"] / kv[1]["n"], kv[0]))
            f_g = lambda kv: [f"<b>{e(kv[0])}</b>", kv[1]["n"], fnum((kv[1]["gf"] + kv[1]["gc"]) / kv[1]["n"]), f'{kv[1]["o25"]} de {kv[1]["n"]}', f'{kv[1]["btts"]} de {kv[1]["n"]}']
            top, low = por_g[:3], por_g[-3:][::-1]
            out.append(f"<h2>{e(top[0][0])}, el equipo con más goles en sus partidos</h2>")
            out.append(_p(f"Sumando casa y fuera, los partidos de <b>{e(top[0][0])}</b> son los que más goles dejan en {nombre} esta temporada: "
                          f"{fnum((top[0][1]['gf'] + top[0][1]['gc']) / top[0][1]['n'])} por partido. En el otro extremo: {e(low[0][0])}, "
                          f"con {fnum((low[0][1]['gf'] + low[0][1]['gc']) / low[0][1]['n'])}."))
            out.append(_tabla(["Equipo", "Partidos", "Goles por partido", "Más de 2,5", "Ambos marcan"], [f_g(x) for x in top + low]))
            out.append(_p("Las tres primeras filas son los equipos con más goles en sus partidos y las tres últimas, los que menos. "
                          "Que un equipo salga aquí no basta para un pick: el rival también tiene que cumplir en su escenario."))
            c0 = por_cero[0]
            out.append(_p(f"Más porterías a cero: <b>{e(c0[0])}</b>, que no encaja en {c0[1]['cero']} de sus {c0[1]['n']} partidos. "
                          "Es el tipo de dato que mira la <a href=\"/guias/ambos-marcan/\">guía de ambos marcan</a> antes de ir al «no»."))
        # mercados
        out.append(f"<h2>Los mercados que más miramos en {nombre}</h2>")
        out.append(_p(f"No hay un mercado fijo para cada liga: sale el que pasa los filtros ese día. Estos son los que más revisamos en {nombre} y el dato de partida de cada uno:"))
        out.append(_tabla(["Mercado", "Ocurre esta temporada", "Qué tiene que pasar para que haya pick"],
                          [["Más de 2,5 goles", f'{fnum(act["o25"], 1)} %', "Local en casa y visitante fuera, los dos con 3 goles o más en 7 de sus últimos 11"],
                           ["Menos de 3,5 goles", f'{fnum(100 - act["o35"], 1)} %', "Dos equipos con partidos cerrados en su escenario y la cuota en 1,40 o más"],
                           ["Ambos marcan", f'{fnum(act["btts"], 1)} %', "Los dos marcan y encajan: el rival encaja al menos 1 gol de media"],
                           ["Doble oportunidad (1X)", f'{fnum(act["local"] + act["empate"], 1)} %', "Local que no pierde en casa y visitante que no gana fuera"]]))
        out.append(_p("La columna central es la media de toda la liga. Un pick necesita mucho más: que los dos equipos concretos estén por encima de esa media y que la cuota de Winamax pague más de lo que dicen los datos."))
        faq.append((f"¿Cuántos goles se marcan por partido en {h['nombre']} esta temporada?",
                    f"{fnum(act['goles'])} goles por partido en los {act['n']} partidos jugados de la temporada {temp}, con un {fnum(act['o25'], 1)} % de partidos con más de 2,5 goles."))
        faq.append((f"¿Cuántas veces gana el local en {h['nombre']}?",
                    f"El {fnum(act['local'], 1)} % de los partidos de la temporada {temp}. El empate sale en el {fnum(act['empate'], 1)} % y el visitante gana el {fnum(act['visit'], 1)} %."))
    faq += [(f"¿Cuántos pronósticos de {h['nombre']} publicáis?",
             f"Los que pasen los filtros. Llevamos {len(cd)} {'pick' if len(cd) == 1 else 'picks'} de {h['nombre']} {'resuelto' if len(cd) == 1 else 'resueltos'} en el histórico; hay jornadas sin ninguno porque ningún partido llega a 7 de 11 y 4 de 6 en los dos equipos."),
            ("¿Qué cuota usáis en los pronósticos?", "La de Winamax en el momento de publicar el pick. Si Winamax no tiene ese mercado, la de Codere o bwin."),
            (f"¿Dónde veo los pronósticos de {h['nombre']} de cada jornada?",
             "En el canal de Telegram de Sportia, cada día a las 12:30 h (hora peninsular), y en esta página en cuanto se publican.")]
    return "".join(out), faq


def _hub_champions(cd, fnum, e):
    out = []
    out.append("<h2>La Champions desde 2024-25: una fase liga de 36 equipos</h2>")
    out.append(_p("La Champions League se juega con una <b>fase liga de 36 equipos</b> en lugar de los grupos de 4. Cada equipo juega 8 partidos contra 8 rivales distintos, 4 en casa y 4 fuera, y todos comparten una sola clasificación."))
    out.append(_tabla(["Puesto en la fase liga", "Qué pasa"],
                      [["1.º a 8.º", "Directo a octavos de final"], ["9.º a 24.º", "Eliminatoria previa a ida y vuelta"], ["25.º a 36.º", "Eliminado, sin pasar a la Europa League"]]))
    out.append(_p("Para apostar, el formato cambia dos cosas. Hay más partidos entre equipos de niveles muy distintos, y en la última jornada muchos equipos se juegan el puesto, no solo pasar o no pasar."))
    out.append("<h2>Por qué la Champions pide más cuidado que una liga</h2>")
    out.append(_p("En una liga, los últimos 11 de cada equipo son contra rivales que se conocen. En la Champions, el local en casa viene de jugar su liga y el rival puede llegar de otra con un ritmo muy diferente."))
    out.append(_p("Además, son de los partidos con más volumen de apuestas de la semana, así que las cuotas de los resultados principales llegan muy ajustadas. Por eso aquí miramos sobre todo goles, ambos marcan y doble oportunidad, donde los datos de cada equipo pesan más que el nombre."))
    out.append("<h2>Qué miramos antes de un pick de Champions</h2>")
    out.append("<ul><li><b>Los últimos 11 en su escenario</b>, como en cualquier partido: el local en casa y el visitante fuera.</li>"
               "<li><b>La forma de los últimos 6</b>, que en diciembre y en febrero suele incluir partidos de liga y de copa.</li>"
               "<li><b>Lo que se juega cada uno</b>: un equipo ya clasificado puede rotar en la última jornada de la fase liga.</li>"
               "<li><b>La ventaja sobre la cuota</b>: sin 5 puntos de ventaja frente a la de Winamax, no hay pick.</li></ul>")
    out.append(_p("Si un partido no pasa los cuatro filtros, no se publica, por grande que sea el cartel."))
    faq = [("¿Cuántos equipos juegan la fase liga de la Champions?", "36. Cada uno juega 8 partidos contra 8 rivales distintos, 4 en casa y 4 fuera, en una única clasificación."),
           ("¿Quién pasa a octavos de final?", "Los 8 primeros de la fase liga van directos. Del 9.º al 24.º juegan una eliminatoria previa a ida y vuelta, y del 25.º al 36.º quedan eliminados."),
           ("¿Publicáis pronósticos de todos los partidos de Champions?", "No. Solo de los que pasan los filtros del método: 7 de 11 y 4 de 6 en los dos equipos, medias que acompañen y 5 puntos de ventaja sobre la cuota."),
           ("¿Qué cuota usáis?", "La de Winamax en el momento de publicar el pick; si no tiene el mercado, la de Codere o bwin.")]
    return "".join(out), faq


# ---------------- /pronosticos/ ----------------
def mercado(txt):
    t = txt.lower()
    if t.startswith("combinada") or "+" in t:
        return "Combinadas y crear apuesta"
    if "tarjeta" in t:
        return "Tarjetas"
    if "1ª parte" in t or "descanso" in t:
        return "Primera parte"
    if "córner" in t or "corner" in t:
        return "Córners"
    if t.startswith("ambos marcan"):
        return "Ambos marcan"
    if "más de" in t or "menos de" in t:
        return "Más/menos goles"
    if t in ("1x", "x2", "12") or t.startswith("gana") or t in ("1", "x", "2"):
        return "Ganador y doble oportunidad"
    if " marca" in t:
        return "Goles de un equipo"
    return "Otros"


def pronosticos_extra(rows, done, hub_url, logo_html, fnum, e):
    out = []
    out.append(f"<h2>Analizamos {N_COMPETICIONES} competiciones cada día</h2>")
    out.append(_p(f"Cada mañana el sistema revisa los partidos de una lista de <b>{N_COMPETICIONES} competiciones</b> y se queda con las que más partidos tienen ese día, "
                  "dando prioridad a las ligas secundarias y a las copas: es donde la cuota suele tardar más en ajustarse."))
    items = "".join(f'<li>{logo_html(c)}' + (f'<a href="{hub_url[c]}">Pronósticos {e(c)}</a>' if c in hub_url else e(c)) + "</li>" for c in COMPETICIONES)
    out.append(f'<ul class="complist">{items}</ul>')
    out.append(_p("LaLiga, la Premier League y la Champions League tienen su propia página con los picks, los resultados y los últimos 11 de cada equipo. "
                  "El resto aparece aquí cuando un partido pasa los filtros."))
    # mercados
    por = {}
    for r in done:
        x = por.setdefault(mercado(r["txt"]), [0, 0, 0.0])
        x[0] += 1; x[1] += r["estado"] == "acierto"; x[2] += r["u"]
    out.append("<h2>Los mercados que publicamos</h2>")
    out.append(_p("Un pronóstico de Sportia puede ser de cualquier mercado que permita comparar los datos con la cuota. Estos son los que han salido hasta hoy:"))
    if por:
        out.append(_tabla(["Mercado", "Picks resueltos", "Aciertos", "Unidades"],
                          [[e(k), v[0], f"{v[1]} de {v[0]}", f'<span class="{"pos" if v[2] >= 0 else "neg"}">{fnum(v[2], sign=True)} u</span>']
                           for k, v in sorted(por.items(), key=lambda kv: (-kv[1][0], kv[0]))]))
    out.append(_p("Los más habituales son los de goles: <a href=\"/guias/mas-menos-goles/\">más/menos goles</a> y <a href=\"/guias/ambos-marcan/\">ambos marcan</a>. "
                  "Dependen de lo que hacen los dos equipos y se pueden comprobar con los últimos 11 de cada uno."))
    out.append("<h2>Cómo leer un pronóstico de Sportia</h2>")
    out.append(_p("Cada pick lleva cinco datos. Si falta uno, no está completo:"))
    out.append(_tabla(["Dato", "Ejemplo", "Qué significa"],
                      [["Partido y competición", "Hull City - Tottenham · EFL Cup", "El partido y dónde se juega"],
                       ["Mercado", "Menos de 2,5 goles", "Lo que tiene que pasar para cobrar"],
                       ["Cuota", "1,88 (Winamax)", "Lo que paga por cada euro en el momento de publicar"],
                       ["Stake", "3/10", "Cuántas unidades lleva, según la probabilidad de los datos"],
                       ["Resultado", "✅ Acierto · +2,64 u", "Se publica al acabar el partido, en respuesta al pick"]]))
    out.append(_p("Si llegas tarde y la cuota ha bajado, el pick ya no es el mismo: con menos cuota, la ventaja sobre la casa se encoge. "
                  "La <a href=\"/guias/que-es-una-cuota/\">guía de las cuotas</a> explica por qué."))
    out.append("<h2>Cuándo salen los pronósticos de hoy</h2>")
    out.append(_p("Los picks del día se publican a las <b>12:30 h (hora peninsular)</b> en el <a href=\"/telegram/\">canal de Telegram</a> y en esta página. "
                  "Salen todos los que pasan los filtros, como mucho dos por partido, con cuotas entre 1,40 y 2,20. Si ningún partido pasa los filtros, ese día no hay pick."))
    faq = [("¿Los pronósticos de Sportia son gratis?", "Sí. Se publican gratis en el canal de Telegram y en esta web, con su resultado y su balance."),
           ("¿Cuántos pronósticos hay al día?", "No hay un número fijo. Los fines de semana salen más, entre semana menos y hay días con ninguno, porque solo se publica lo que pasa los cuatro filtros del método."),
           ("¿De qué competiciones hay pronósticos?", f"De una lista de {N_COMPETICIONES}: LaLiga, Premier League, Serie A, Bundesliga, Ligue 1, competiciones europeas, copas y ligas secundarias como LaLiga 2, la Championship, la Serie B o la Eredivisie. También ligas de otros países, como la MLS, México, Argentina, Brasil, Noruega, Polonia o la India, y ligas femeninas."),
           ("¿Qué stake se usa?", "Entre 2/10 y 4/10, según la probabilidad que ven los datos. 1 u = 100 €, y el stake no se sube nunca para recuperar un fallo.")]
    out.append(_faq_html(faq, e))
    return '<div class="prose">' + "".join(out) + "</div>", faq


# ---------------- histórico ----------------
def rachas(done):
    """(mejor racha de aciertos, peor racha de fallos) en orden cronológico."""
    best = worst = cur_ok = cur_ko = 0
    for r in sorted(done, key=lambda r: (r["fecha"], (r.get("hora") or "") < "06:00", r.get("hora") or "")):  # lo de madrugada se juega al final del día
        if r["estado"] == "acierto":
            cur_ok += 1; cur_ko = 0
        else:
            cur_ko += 1; cur_ok = 0
        best, worst = max(best, cur_ok), max(worst, cur_ko)
    return best, worst


def caida_maxima(curve):
    pico, caida = 0.0, 0.0
    for _, v in curve:
        pico = max(pico, v)
        caida = max(caida, pico - v)
    return caida


def por_mes(done):
    m = {}
    for r in done:
        x = m.setdefault(r["fecha"][:7], [0, 0, 0.0, 0.0])
        x[0] += 1; x[1] += r["estado"] == "acierto"; x[2] += r["u"]; x[3] += r["stake_f"]
    return sorted(m.items(), reverse=True)


def tabla_meses(done, fnum):
    return _tabla(["Mes", "Picks", "Aciertos", "Unidades", "Yield"],
                  [[f'{MESES[int(k[5:]) - 1].capitalize()} {k[:4]}', v[0], f"{v[1]} de {v[0]}",
                    f'<span class="{"pos" if v[2] >= 0 else "neg"}">{fnum(v[2], sign=True)} u</span>', f'{fnum(pct(v[2], v[3]), 1, True)} %'] for k, v in por_mes(done)])


def historico_extra(done, s, fnum, e, fecha_larga):
    out = []
    if not done:
        return "", []
    out.append("<h2>Rendimiento por mes</h2>")
    out.append(_p("El balance de cada mes, con los mismos picks que el resto de la página. Se actualiza cada día al cerrar los resultados."))
    out.append(tabla_meses(done, fnum))
    # por mercado y por cuota
    por = {}
    for r in done:
        x = por.setdefault(mercado(r["txt"]), [0, 0, 0.0, 0.0])
        x[0] += 1; x[1] += r["estado"] == "acierto"; x[2] += r["u"]; x[3] += r["stake_f"]
    out.append("<h2>Rendimiento por mercado</h2>")
    out.append(_tabla(["Mercado", "Picks", "Aciertos", "Unidades", "Yield"],
                      [[e(k), v[0], f"{v[1]} de {v[0]}", f'<span class="{"pos" if v[2] >= 0 else "neg"}">{fnum(v[2], sign=True)} u</span>', f'{fnum(pct(v[2], v[3]), 1, True)} %']
                       for k, v in sorted(por.items(), key=lambda kv: (-kv[1][0], kv[0]))]))
    tramos = [("Menos de 1,50", 0, 1.50), ("1,50 a 1,79", 1.50, 1.80), ("1,80 a 2,20", 1.80, 2.21), ("Más de 2,20", 2.21, 99)]
    ft = []
    for n, lo, hi in tramos:
        rr = [r for r in done if lo <= r["cuota_f"] < hi]
        if rr:
            ok = sum(r["estado"] == "acierto" for r in rr); u = sum(r["u"] for r in rr); st = sum(r["stake_f"] for r in rr)
            need = sum(1 / r["cuota_f"] for r in rr) / len(rr) * 100
            ft.append([n, len(rr), f"{fnum(pct(ok, len(rr)), 1)} %", f"{fnum(need, 1)} %", f'<span class="{"pos" if u >= 0 else "neg"}">{fnum(u, sign=True)} u</span>'])
    out.append("<h2>Rendimiento por tramo de cuota</h2>")
    out.append(_p("La columna «Acierto necesario» es el porcentaje que hace falta para no perder a esas cuotas. Ganar dinero no es acertar mucho: es acertar <b>más de lo que pide la cuota</b>."))
    out.append(_tabla(["Cuota", "Picks", "Acierto", "Acierto necesario", "Unidades"], ft))
    # rachas
    best, worst = rachas(done)
    caida = caida_maxima(s["curve"])
    dias = {}
    for r in done:
        dias[r["fecha"]] = dias.get(r["fecha"], 0) + r["u"]
    mejor = max(dias.items(), key=lambda kv: kv[1]); peor = min(dias.items(), key=lambda kv: kv[1])
    out.append("<h2>Rachas y caídas</h2>")
    out.append(_tabla(["Dato", "Valor"],
                      [["Mejor racha de aciertos seguidos", best], ["Peor racha de fallos seguidos", worst],
                       ["Mejor día", f'{fecha_larga(mejor[0])} · <span class="pos">{fnum(mejor[1], sign=True)} u</span>'],
                       ["Día más flojo", f'{fecha_larga(peor[0])} · <span class="{"pos" if peor[1] >= 0 else "neg"}">{fnum(peor[1], sign=True)} u</span>'],
                       ["Mayor caída desde un máximo (al cierre de cada día)", f"{fnum(caida)} u"]]))
    out.append(_p("La mayor caída es lo más que ha bajado el beneficio desde su punto más alto. Es el dato que dice cuánto bank hace falta para seguir los picks sin pasarlo mal; lo explica la <a href=\"/guias/gestion-del-bank/\">guía de gestión del bank</a>."))
    faq = [("¿Qué es el yield?", "Es el beneficio dividido entre todo lo apostado, en porcentaje. Un yield del +10 % significa que, de media, cada 100 € apostados han dejado 10 € de beneficio."),
           ("¿Se puede borrar un pick del histórico?", "No. Todo pick publicado en el canal de Telegram entra en el histórico y se queda, acierte o falle. Solo sale lo que nunca llegó a publicarse."),
           ("¿Cada cuánto se actualiza el histórico?", "Cada día. Los resultados se cierran al acabar los partidos y la web se actualiza con el balance, las tablas por mes, mercado y cuota, y el gráfico."),
           ("¿Cuántos picks hacen falta para fiarse de un histórico?", "Cuantos más, mejor. Con menos de 100 picks, una buena o mala semana mueve mucho el yield. Por eso enseñamos todos los picks y no solo el resumen.")]
    return '<div class="prose">' + "".join(out) + "</div>", faq


# ---------------- Telegram ----------------
def telegram_extra(done, s, fnum, e):
    out = []
    out.append("<h2>Cómo unirte al canal en tres pasos</h2>")
    out.append("<ol><li><b>Abre Telegram</b> en el móvil o en el ordenador. Si no lo tienes, es gratis en Android, iPhone y web.</li>"
               "<li><b>Entra en <a href=\"https://t.me/sportiapicks\">t.me/sportiapicks</a></b> o busca «sportiapicks» en el buscador de Telegram.</li>"
               "<li><b>Pulsa «Unirse»</b>. Si activas las notificaciones, los picks te llegan en cuanto salen.</li></ol>")
    out.append(_p("No hace falta registrarse en ninguna casa ni dar ningún dato: el canal es público y gratis."))
    if done:
        out.append("<h2>El balance del canal, mes a mes</h2>")
        out.append(_p(f"Estos son los números de todo lo publicado en el canal: <b>{s['picks']} picks resueltos, {s['aciertos']} aciertos y "
                      f"<span class=\"{'pos' if s['units'] >= 0 else 'neg'}\">{fnum(s['units'], sign=True)} u</span></b>. Se actualizan cada día."))
        out.append(tabla_meses(done, fnum))
    out.append("<h2>Cómo saber si un canal de pronósticos es fiable</h2>")
    out.append(_p("Hay muchísimos canales de Telegram de apuestas, y muchos enseñan solo los aciertos. Antes de seguir a cualquiera, también a nosotros, comprueba cinco cosas:"))
    out.append(_tabla(["Qué mirar", "Señal buena", "Señal de alarma"],
                      [["Histórico", "Público, con todos los picks y sus fallos", "Solo capturas de boletos ganados"],
                       ["Resultados", "Yield y unidades, con el número de picks", "«90 % de acierto» sin decir a qué cuotas"],
                       ["Cuotas", "De una casa con licencia en España, en el momento de publicar", "Cuotas que nadie puede encontrar"],
                       ["Stake", "Escala fija y moderada, sin subir para recuperar", "«Mete fuerte» o stakes 10/10 a diario"],
                       ["Promesas", "Ninguna: los datos fallan a veces", "Fijas, apuestas seguras o «dinero fácil»"]]))
    out.append(_p("Si un canal te vende «fijas», desconfía: si un pick fuera seguro, no haría falta venderlo. "
                  "Lo que sí puedes exigir es transparencia, y en Sportia está en el <a href=\"/historico/\">histórico</a>, pick a pick."))
    faq = [("¿Necesito cuenta en Winamax para seguir los picks?", "No. Damos la cuota de Winamax como referencia porque es la que usamos para las cuentas. Cada uno apuesta, si quiere, donde prefiera, siempre en una casa con licencia en España."),
           ("¿Qué pasa si llego tarde y la cuota ha bajado?", "El pick se cuenta en el histórico con la cuota del momento de publicar. Si a ti te la ofrecen más baja, la ventaja es menor: con mucha diferencia, es mejor dejarlo pasar.")]
    return "".join(out), faq


def bank_simulado(s, fnum):
    """Bank de 100 u desde el primer pick."""
    return 100 + s["units"], caida_maxima(s["curve"])
