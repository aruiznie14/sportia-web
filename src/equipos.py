"""Fichas de equipo (/equipos/<equipo>/): clasificación de esta temporada, últimos 11 en casa y fuera, forma de los
últimos 6, próximos partidos con su previa y picks del histórico. Solo datos reales (data/ligas/*.csv y data/historial.csv)."""
from previas import _coincide, _claves, _norm, _stats, _tabla_partidos, _ultimos, slug


def clasificacion(ms, desde):
    """Tabla de la temporada actual: {equipo: {pos, pj, v, e, d, gf, gc, pts}}."""
    t = {}
    for m in (m for m in ms if m["f"] >= desde):
        for eq, gf, gc in ((m["h"], m["hg"], m["ag"]), (m["a"], m["ag"], m["hg"])):
            x = t.setdefault(eq, {"pj": 0, "v": 0, "e": 0, "d": 0, "gf": 0, "gc": 0, "pts": 0})
            x["pj"] += 1; x["gf"] += gf; x["gc"] += gc
            if gf > gc: x["v"] += 1; x["pts"] += 3
            elif gf == gc: x["e"] += 1; x["pts"] += 1
            else: x["d"] += 1
    orden = sorted(t, key=lambda k: (-t[k]["pts"], -(t[k]["gf"] - t[k]["gc"]), -t[k]["gf"], k))
    for i, k in enumerate(orden, 1):
        t[k]["pos"] = i
    return t


def url_equipo(nombre):
    return f"equipos/{slug(nombre)}/"


def _forma(ms, eq, n=6):
    mm = [m for m in ms if eq in (m["h"], m["a"])][-n:]
    out = []
    for m in mm:
        gf, gc = (m["hg"], m["ag"]) if m["h"] == eq else (m["ag"], m["hg"])
        out.append("V" if gf > gc else ("E" if gf == gc else "D"))
    return out, mm


def _pl(n, sing, plur):
    return f"{n} {sing if n == 1 else plur}"


def _ved(x):
    return f"{_pl(x['v'], 'victoria', 'victorias')}, {_pl(x['e'], 'empate', 'empates')} y {_pl(x['d'], 'derrota', 'derrotas')}"


def _cuadros(forma):
    col = {"V": "#B1FB18", "E": "#A9B1E6", "D": "#FF4D5E"}
    return "".join(f'<span style="display:inline-block;width:34px;height:34px;line-height:34px;text-align:center;border-radius:8px;'
                   f'margin-right:6px;font-weight:900;color:#030529;background:{col[r]}">{r}</span>' for r in forma)


def ficha(eq, raw_names, hub, ms, tabla, rows, previas_eq, fnum, e, fecha_larga, hoy):
    """Devuelve (ruta, title, desc, body, crumbs, schema)."""
    sc = _stats(_ultimos(ms, eq, "casa"), "casa")
    sf = _stats(_ultimos(ms, eq, "fuera"), "fuera")
    mc, mf = _ultimos(ms, eq, "casa"), _ultimos(ms, eq, "fuera")
    cl = tabla.get(eq)
    forma, mm6 = _forma(ms, eq)
    ult = ms[-1]["f"]
    url = url_equipo(eq)

    pos_txt = (f"Va <b>{cl['pos']}.º en {e(hub['nombre'])} con {cl['pts']} puntos</b> en {cl['pj']} partidos "
               f"({_ved(cl)}; {cl['gf']} goles a favor y {cl['gc']} en contra).") if cl else ""
    intro = (f"<p>En sus últimos {sc['n']} partidos en casa, {e(eq)} suma <b>{_ved(sc)}</b>; "
             f"fuera, {sf['v']}-{sf['e']}-{sf['d']} en sus últimos {sf['n']}. {pos_txt}</p>")

    def fila(nombre, a, b):
        return f"<tr><td>{nombre}</td><td>{a}</td><td>{b}</td></tr>"
    def nd(x, d=1):
        return fnum(x, d) if x is not None else "—"
    comp = ('<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Últimos 11</th><th>En casa</th><th>Fuera</th></tr></thead><tbody>'
            + fila("Victorias-empates-derrotas", f"{sc['v']}-{sc['e']}-{sc['d']}", f"{sf['v']}-{sf['e']}-{sf['d']}")
            + fila("Goles a favor por partido", fnum(sc["gf"]), fnum(sf["gf"]))
            + fila("Goles en contra por partido", fnum(sc["gc"]), fnum(sf["gc"]))
            + fila("Más de 2,5 goles", f"{sc['o25']} de {sc['n']}", f"{sf['o25']} de {sf['n']}")
            + fila("Ambos marcan", f"{sc['btts']} de {sc['n']}", f"{sf['btts']} de {sf['n']}")
            + fila("Portería a cero", f"{sc['cero']} de {sc['n']}", f"{sf['cero']} de {sf['n']}")
            + fila("Se queda sin marcar", f"{sc['sinmarcar']} de {sc['n']}", f"{sf['sinmarcar']} de {sf['n']}")
            + fila("Córners a favor por partido", nd(sc["cor"]), nd(sf["cor"]))
            + fila("Tarjetas amarillas por partido", nd(sc["tar"]), nd(sf["tar"]))
            + "</tbody></table></div>")

    # Lectura: el contraste más grande entre casa y fuera, con números
    dif = sc["gf"] - sf["gf"]
    if abs(dif) >= 0.5:
        lectura = (f"<p>La diferencia está en el gol: {e(eq)} marca {fnum(sc['gf'])} por partido en casa y {fnum(sf['gf'])} fuera. "
                   f"Por eso sus datos de casa y de fuera no se mezclan en el método: son casi dos equipos distintos.</p>")
    elif abs(sc["gc"] - sf["gc"]) >= 0.5:
        lectura = (f"<p>Lo que cambia es la defensa: encaja {fnum(sc['gc'])} goles por partido en casa y {fnum(sf['gc'])} fuera. "
                   f"Ese contraste es el que miramos antes de cualquier pick de goles.</p>")
    else:
        lectura = (f"<p>Es un equipo parecido en casa y fuera: {fnum(sc['gf'])} y {fnum(sf['gf'])} goles a favor por partido, "
                   f"{fnum(sc['gc'])} y {fnum(sf['gc'])} en contra. Aun así, el método siempre separa los dos escenarios.</p>")

    forma_html = ""
    if forma:
        det = " · ".join(f"{m['h']} {m['hg']}-{m['ag']} {m['a']}" for m in reversed(mm6))
        forma_html = (f"<h2>Forma: {_pl(forma.count('V'), 'victoria', 'victorias')} en los últimos {len(forma)}</h2><p>{_cuadros(forma)}</p>"
                      f"<p style=\"font-size:15px\">Del más antiguo al más reciente. Últimos resultados: {e(det)}.</p>")

    prox = ""
    if previas_eq:
        prox = "<h2>Próximos partidos</h2><ul style=\"padding-left:22px\">" + "".join(
            f'<li><a href="/{u}">Pronóstico {e(pa["h"])} vs {e(pa["a"])}</a> · {pa["k"].strftime("%d/%m %H:%M")} h</li>' for pa, u in previas_eq) + "</ul>"

    claves = set()
    for n in raw_names:
        claves |= _claves(eq, n)
    picks = [r for r in rows if " - " in r["partido"] and any(_coincide(lado, claves) for lado in r["partido"].split(" - ", 1))]
    picks_html = ""
    if picks:
        filas = "".join(
            f'<tr><td>{r["fecha"][8:]}/{r["fecha"][5:7]}</td><td>{e(r["partido"])}</td><td>{e(r["txt"])}</td><td>{fnum(r["cuota_f"])}</td>'
            f'<td class="{"pos" if r["u"] >= 0 else "neg"}">{fnum(r["u"], sign=True) + " u" if r["estado"] in ("acierto", "fallo") else ("Nulo" if r["estado"] == "nulo" else "Pendiente")}</td></tr>'
            for r in picks[:10])
        picks_html = (f"<h2>Picks de Sportia con {e(eq)}</h2><div style=\"overflow-x:auto\" class=\"tbl\"><table><thead><tr><th>Fecha</th><th>Partido</th>"
                      f"<th>Pick</th><th>Cuota</th><th>Resultado</th></tr></thead><tbody>{filas}</tbody></table></div>"
                      f"<p>Todos, aciertos y fallos, en el <a href=\"/historico/\">histórico de pronósticos</a>.</p>")

    body = f"""<div class="wrap prose"><h1 style="margin-top:20px">Estadísticas <span class="accent">{e(eq)}</span>: últimos 11 en casa y fuera</h1>
<p class="byline">Por <a href="/autor/alejandro-ruiz/">Alejandro Ruiz</a> · Datos hasta el {fecha_larga(ult.isoformat())} · Fuente: football-data.co.uk</p>
{intro}
{comp}
{lectura}
{forma_html}
{prox}
<h2>{e(eq)} en casa: sus últimos {sc['n']}</h2>{_tabla_partidos(mc, eq, "casa", fecha_larga, e)}
<h2>{e(eq)} fuera: sus últimos {sf['n']}</h2>{_tabla_partidos(mf, eq, "fuera", fecha_larga, e)}
{picks_html}
<h2>Cómo usamos estos datos</h2>
<p>Un pick con {e(eq)} solo sale si sus últimos 11 en el escenario del partido y los del rival lo respaldan en al menos 7 de 11, con 4 de los últimos 6 y medias que acompañen. Los cuatro filtros están en <a href="/metodo/">el método Sportia</a>.</p>
<p>Más: <a href="/pronosticos/{hub['slug']}/">pronósticos de {e(hub['nombre'])}</a> · <a href="/equipos/">todos los equipos</a> · <a href="/guias/mas-menos-goles/">guía de más/menos goles</a>.</p></div>"""

    title = f"Estadísticas {eq}: últimos 11 en casa y fuera | Sportia"
    if len(title) > 60:
        title = f"Estadísticas {eq}: últimos 11 | Sportia"
    desc = (f"Estadísticas de {eq}: {sc['v']}-{sc['e']}-{sc['d']} en sus últimos 11 en casa y {sf['v']}-{sf['e']}-{sf['d']} fuera. "
            f"Goles, más de 2,5, ambos marcan, córners, forma y próximos partidos.")[:155]
    schema = [{"@type": "SportsTeam", "name": eq, "sport": "Fútbol", "url": f"https://sportiapicks.com/{url}",
               "memberOf": {"@type": "SportsOrganization", "name": hub["nombre"]}}]
    crumbs = [("Equipos", "/equipos/"), (eq, "/" + url)]
    return url + "index.html", title, desc, body, crumbs, schema
