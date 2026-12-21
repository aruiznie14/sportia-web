"""Guías de apuestas de Sportia (fase P1). Cada guía sigue la plantilla de la Guía de redacción:
respuesta + tabla arriba, ejemplo real del histórico, tabla de casos, cálculo, errores, uso en el método y FAQ.
build.py llama a guias(ctx) y pinta cada una con la plantilla común."""


def _tabla(cab, filas):
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f'<div style="overflow-x:auto" class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _picks(rows, fnum, e):
    """Tabla de picks reales del histórico."""
    f = []
    for r in rows:
        res = f'<span class="{"pos" if r["u"] >= 0 else "neg"}">{fnum(r["u"], sign=True)} u</span>' if r["estado"] in ("acierto", "fallo") else "Pendiente"
        f.append([f'{r["fecha"][8:]}/{r["fecha"][5:7]}', f'<b>{e(r["partido"])}</b>' + (f' ({e(r["marcador"])})' if r.get("marcador") else ""),
                  e(r["txt"]), fnum(r["cuota_f"]), f'{int(r["stake_f"])}/10', res])
    return _tabla(["Fecha", "Partido", "Pick", "Cuota", "Stake", "Resultado"], f)


def _resumen(rows, fnum):
    d = [r for r in rows if r["estado"] in ("acierto", "fallo")]
    ok = sum(r["estado"] == "acierto" for r in d)
    u = sum(r["u"] for r in d)
    return len(d), ok, u


def guias(rows, done, s, fnum, e, fecha_larga):
    pick = lambda pred: [r for r in rows if pred(r["txt"].lower())]
    es_goles = lambda t: ("más de" in t or "menos de" in t) and "tarjeta" not in t and "córner" not in t and "corner" not in t and "+" not in t
    goles = pick(es_goles)
    btts = pick(lambda t: t.startswith("ambos marcan"))
    out = []

    # ---------------- 1. Stake ----------------
    st_done = [r for r in done]
    st_med = sum(r["stake_f"] for r in st_done) / len(st_done) if st_done else 0
    por_stake = {}
    for r in st_done:
        k = int(r["stake_f"]); v = por_stake.setdefault(k, [0, 0, 0.0]); v[0] += 1; v[1] += r["estado"] == "acierto"; v[2] += r["u"]
    filas_st = [[f"{k}/10", n, f"{ok} de {n}", f'<span class="{"pos" if u >= 0 else "neg"}">{fnum(u, sign=True)} u</span>'] for k, (n, ok, u) in sorted(por_stake.items())]
    out.append(dict(
        slug="que-es-el-stake", crumb="Qué es el stake",
        title="Qué es el stake en apuestas y cómo se calcula | Sportia",
        desc="Qué es el stake en apuestas: cuánto apuestas en cada pick según su confianza. Escala del 1 al 10, unidades, ejemplos reales del histórico y errores habituales.",
        h1='Qué es el <span class="accent">stake</span> en apuestas',
        faq=[("¿Qué significa stake 3/10?", "Que el pick lleva 3 unidades de una escala de 10. En Sportia, con 1 u = 100 €, son 300 € en juego."),
             ("¿El stake alto significa que el pick no puede fallar?", "No. Significa que los datos lo ven más probable que otros picks, pero sigue pudiendo fallar. Un stake 4/10 que falla resta 4,00 u."),
             ("¿Tengo que apostar 100 € por unidad como Sportia?", "No. La unidad de Sportia sirve para llevar las cuentas. Tu unidad debe salir de tu propio bank: lo habitual es entre el 1 % y el 2 %."),
             ("¿Se puede subir el stake para recuperar un fallo?", "No en Sportia. El stake de cada pick sale de sus datos, no de lo que pasó en el anterior.")],
        related=["gestion-del-bank", "que-es-una-cuota"],
        body=f"""<p>El stake es <b>la cantidad que apuestas en un pick, medida en unidades sobre una escala del 1 al 10</b>. Un stake 3/10 significa 3 unidades; en Sportia, con 1 u = 100 €, son 300 €. Cuanto más probable ven los datos el pick, más stake lleva.</p>
{_tabla(["Stake", "Unidades", "En Sportia (1 u = 100 €)", "Si acierta a cuota 1,80", "Si falla"],
        [["2/10", "2 u", "200 €", '<span class="pos">+1,60 u</span>', '<span class="neg">−2,00 u</span>'],
         ["3/10", "3 u", "300 €", '<span class="pos">+2,40 u</span>', '<span class="neg">−3,00 u</span>'],
         ["4/10", "4 u", "400 €", '<span class="pos">+3,20 u</span>', '<span class="neg">−4,00 u</span>']])}
<p>La tabla enseña lo que más se olvida: <b>un fallo resta el stake entero</b>, y un acierto suma bastante menos. A cuota 1,80, un fallo con stake 4 se come dos aciertos con stake 2… y algo más.</p>

<h2>El stake en picks reales</h2>
<p>En el <a href="/historico/">histórico de pronósticos</a> el stake medio es de <b>{fnum(st_med, 1)}/10</b>. Así ha ido cada nivel de stake hasta hoy:</p>
{_tabla(["Stake", "Picks", "Aciertos", "Unidades"], filas_st)}
<p>Con tan pocos picks, la tabla todavía cambia mucho con cada resultado. Lo que sí se ve ya es el peso de los fallos: el Juventus - Monza y el Castellón - Albacete, los dos con stake 4/10, restaron <b>−8,00 u</b> entre los dos.</p>

<h2>Por qué se apuesta en unidades y no en euros</h2>
<p>Las unidades permiten comparar resultados aunque cada uno apueste una cantidad distinta. «+11 u» significa lo mismo para quien juega con 1 € por unidad que para quien juega con 100 €.</p>
<p>También frenan los impulsos. Si decides antes que tu unidad son 10 € y que nunca pasarás de stake 4, ya sabes que ninguna apuesta superará los 40 €, venga de una buena racha o de una mala.</p>

<h2>Cómo calcular tu stake</h2>
<p>Primero se fija la unidad y después se aplica la escala. Es una cuenta de dos pasos:</p>
<ul><li><b>Tu unidad</b> = bank × 1 %. Con un bank de 500 €, la unidad son 5 €.</li>
<li><b>Lo que apuestas</b> = unidad × stake. Un stake 3/10 con esa unidad son 15 €.</li></ul>
<p>La unidad se recalcula cada cierto tiempo, no después de cada apuesta: por ejemplo, el día 1 de cada mes. Así una mala semana no te obliga a cambiar las cuentas cada día. Lo explicamos con más detalle en la <a href="/guias/gestion-del-bank/">guía de gestión del bank</a>.</p>

<h2>Errores habituales con el stake</h2>
<h3>Subir el stake para recuperar</h3>
<p>Es el error que más dinero cuesta. Tras un fallo de −4,00 u, apostar 8 u al siguiente pick no corrige nada: duplica el riesgo de un pick que tiene las mismas opciones que cualquier otro.</p>
<h3>Usar siempre el stake máximo</h3>
<p>Si todo va con stake 10, la escala deja de servir. Los picks no son igual de probables, y el stake tiene que reflejarlo.</p>
<h3>Confundir confianza con certeza</h3>
<p>Un stake alto dice que los datos son mejores que en otros picks, no que el resultado esté asegurado. El Castellón - Albacete llevaba stake 4/10 y acabó 3-1, con los dos marcando.</p>

<h2>Cómo pone el stake Sportia</h2>
<p>Usamos una escala corta: <b>entre 2/10 y 4/10</b>, según la probabilidad que ven los datos en los últimos 11 y los últimos 6. Nunca subimos el stake para recuperar un fallo: el siguiente pick lleva el que le toca por sus datos. Los filtros completos están en <a href="/metodo/">el método Sportia</a>.</p>"""))

    # ---------------- 2. Gestión del bank ----------------
    dias = []
    for d in sorted({r["fecha"] for r in done}):
        dd = [r for r in done if r["fecha"] == d]
        u = sum(r["u"] for r in dd)
        dias.append([fecha_larga(d), len(dd), f'{sum(r["estado"] == "acierto" for r in dd)} de {len(dd)}', f'<span class="{"pos" if u >= 0 else "neg"}">{fnum(u, sign=True)} u</span>'])
    out.append(dict(
        slug="gestion-del-bank", crumb="Gestión del bank",
        title="Gestión del bank en apuestas: cómo hacerlo | Sportia",
        desc="Gestión del bank en apuestas: cuánto dinero reservar, cuánto vale cada unidad y cómo aguantar una mala racha sin perder el control. Con ejemplos y reglas claras.",
        h1='Gestión del <span class="accent">bank</span> en apuestas',
        faq=[("¿Cuánto dinero necesito para empezar?", "El que puedas perder entero sin que cambie nada en tu mes. No hay una cifra mínima: con 100 € y unidades de 1 € se llevan las mismas cuentas que con 10.000 €."),
             ("¿Qué porcentaje del bank es una unidad?", "Entre el 1 % y el 2 %. Con el 1 %, una racha de 10 fallos con stake 3 se lleva el 30 % del bank, no todo."),
             ("¿Puedo añadir dinero al bank si lo pierdo?", "No es buena idea. Si el bank se acaba, se para y se revisa qué ha pasado. Rellenarlo es la forma más común de perder el control."),
             ("¿Qué hago si apostar deja de ser un entretenimiento?", "Para y pide ayuda. En juegoseguro.es hay información y puedes pedir la autoexclusión en el RGIAJ.")],
        related=["que-es-el-stake", "que-es-una-cuota"],
        body=f"""<p>Gestionar el bank es <b>separar el dinero que dedicas a apostar y repartirlo en unidades pequeñas</b>, de forma que una mala racha no te deje sin nada. La regla básica: cada unidad vale entre el 1 % y el 2 % del bank, y el bank es dinero que puedes perder.</p>
{_tabla(["Bank", "Unidad (1 %)", "Stake 2/10", "Stake 4/10", "10 fallos seguidos con stake 3"],
        [["100 €", "1 €", "2 €", "4 €", "−30 € (queda el 70 %)"],
         ["500 €", "5 €", "10 €", "20 €", "−150 € (queda el 70 %)"],
         ["1.000 €", "10 €", "20 €", "40 €", "−300 € (queda el 70 %)"]])}
<p>La última columna es la que importa: con unidades del 1 %, ni una racha de 10 fallos seguidos acaba con el bank. Con unidades del 10 %, tres fallos con stake 3 se lo llevarían entero.</p>

<h2>Las rachas existen, también con buenos datos</h2>
<p>Así se han movido las unidades del <a href="/historico/">histórico de Sportia</a> día a día:</p>
{_tabla(["Día", "Picks", "Aciertos", "Unidades del día"], dias)}
<p>Un día con 3 aciertos y 1 fallo puede acabar casi plano si el fallo lleva el stake más alto. Por eso el bank se mide en semanas y meses, no en días.</p>

<h2>Las cuatro reglas del bank</h2>
<p>No hace falta más. Lo difícil no es entenderlas, es cumplirlas un domingo por la noche:</p>
<ul><li><b>Un bank separado.</b> Una cantidad fija, apartada del dinero de casa, que puedas perder entera.</li>
<li><b>Unidad del 1-2 %.</b> Se calcula al empezar y se revisa cada mes, no después de cada apuesta.</li>
<li><b>Stake según los datos.</b> Nunca según el resultado de la apuesta anterior.</li>
<li><b>Todo apuntado.</b> Fecha, pick, cuota, stake y resultado, como en nuestro histórico.</li></ul>
<p>Si en algún momento rompes una de las cuatro, es el momento de parar, no de compensar.</p>

<h2>Cuándo recalcular la unidad</h2>
<p>Una vez al mes, con el bank que tengas ese día. Si empezaste con 500 € y a final de mes tienes 560 €, la unidad pasa de 5 € a 5,60 €. Si tienes 440 €, baja a 4,40 €.</p>
<p>Así la unidad crece cuando el bank crece y se encoge cuando baja, sin decisiones en caliente.</p>

<h2>Errores habituales con el bank</h2>
<h3>Rellenar el bank cuando se acaba</h3>
<p>Si el bank llega a cero, el plan ha fallado. Meter más dinero sin revisar qué ha pasado es repetir el mismo plan con más riesgo.</p>
<h3>Perseguir pérdidas</h3>
<p>Tras un mal día, la tentación es buscar un partido «para recuperar». Ese partido no existe: cada apuesta tiene sus propias opciones, da igual lo que pasara antes.</p>
<h3>Mezclar el bank con otros gastos</h3>
<p>Si el dinero de apostar sale de la misma cuenta que el alquiler, no hay bank. Hay un riesgo sin límite.</p>

<h2>Cómo lo llevamos en Sportia</h2>
<p>Contamos todo en unidades fijas: <b>1 u = 100 €</b>, con stakes entre 2/10 y 4/10 y como mucho 5 picks al día. Cada resultado va al <a href="/historico/">histórico</a> en cuanto acaba el partido, gane o pierda. Cómo elegimos cada stake lo explica la <a href="/guias/que-es-el-stake/">guía del stake</a>.</p>
<div class="box warn"><p><b>Ojo:</b> ninguna gestión del bank convierte las apuestas en una forma de ganar dinero. Si el juego deja de ser un entretenimiento, para y pide ayuda en <a href="https://www.juegoseguro.es">juegoseguro.es</a>.</p></div>"""))

    # ---------------- 3. Ambos marcan ----------------
    n_b, ok_b, u_b = _resumen(btts, fnum)
    out.append(dict(
        slug="ambos-marcan", crumb="Ambos marcan",
        title="Qué es ambos marcan en apuestas y cómo funciona | Sportia",
        desc="Ambos marcan: se cobra el «sí» si los dos equipos hacen al menos un gol y el «no» si alguno se queda a cero. Ejemplos reales, tabla de resultados y errores.",
        h1='Qué es <span class="accent">ambos marcan</span>',
        faq=[("¿Cuentan los goles de la prórroga en ambos marcan?", "No, salvo que la casa diga lo contrario. Los mercados de goles se liquidan con el resultado al final de los 90 minutos más el descuento."),
             ("¿Cuenta un gol en propia puerta?", "Sí. Cuenta para el equipo al que se le da el gol en el marcador, no para el que lo marca."),
             ("¿Ambos marcan «no» es lo mismo que menos de 1,5 goles?", "No. Un 3-0 es «no» en ambos marcan y, a la vez, más de 1,5 goles."),
             ("¿Qué pasa si el partido se suspende?", "Depende de las normas de cada casa. Lo habitual es anular la apuesta si no se juega en las 24-48 horas siguientes.")],
        related=["mas-menos-goles", "que-es-una-cuota"],
        body=f"""<p>Ambos marcan es un mercado con dos opciones: <b>«sí» se cobra si los dos equipos hacen al menos un gol; «no», si alguno se queda a cero</b>. El ganador del partido da igual: un 1-1 y un 4-2 son «sí»; un 0-0 y un 3-0 son «no».</p>
{_tabla(["Resultado", "Ambos marcan: Sí", "Ambos marcan: No"],
        [["0-0", "Pierde", '<span class="pos">Gana</span>'], ["1-0 o 3-0", "Pierde", '<span class="pos">Gana</span>'],
         ["1-1", '<span class="pos">Gana</span>', "Pierde"], ["3-1 o 4-2", '<span class="pos">Gana</span>', "Pierde"]])}
<p>Es un mercado de goles, no de ganador. Por eso sirve para partidos en los que los datos ven claro cuántos goles habrá, pero no quién se los lleva.</p>

<h2>Ambos marcan en picks reales</h2>
<p>En el <a href="/historico/">histórico de pronósticos</a> hemos publicado {len(btts)} picks de ambos marcan{f", con {ok_b} aciertos en {n_b} resueltos y <b>{fnum(u_b, sign=True)} u</b>" if n_b else ""}:</p>
{_picks(btts, fnum, e)}
<p>El Castellón - Albacete es un buen ejemplo de cómo se pierde un «no»: el Albacete marcó un solo gol y bastó. En este mercado, el equipo que más ataca da igual si el otro también marca uno.</p>

<h2>Cómo se lee la cuota de ambos marcan</h2>
<p>Las dos opciones suelen estar cerca de 1,80-2,00 en partidos igualados. Pasadas a probabilidad: una cuota de 1,80 en el «sí» es un 55,6 %, y 2,00 en el «no» es un 50 %. La suma pasa del 100 % por el margen de la casa, como explica la <a href="/guias/que-es-una-cuota/">guía de la cuota</a>.</p>
<p>El «sí» baja de cuota cuando los dos equipos marcan mucho y encajan mucho. El «no» baja cuando uno de los dos tiene una defensa sólida o un ataque que casi no marca.</p>

<h2>Qué datos mirar antes de apostar ambos marcan</h2>
<p>Hacen falta los dos lados del partido, no solo uno:</p>
<ul><li><b>Cuántos partidos marca el local en casa</b> y cuántos marca el visitante fuera.</li>
<li><b>Cuántos partidos se queda cada uno a cero</b>, en el mismo escenario.</li>
<li><b>Las medias de goles a favor y en contra</b> de la temporada y de los últimos 6.</li></ul>
<p>Si el local marca en 9 de sus últimos 11 en casa y el visitante encaja en 9 de sus últimos 11 fuera, el gol del local es muy probable. Falta saber si el visitante marca: el «sí» necesita las dos mitades.</p>

<h2>Errores habituales con ambos marcan</h2>
<h3>Mirar solo al favorito</h3>
<p>Un equipo que gana 4-0 cada semana no ayuda al «sí»: ayuda al «no». Lo que pide el mercado es que marque también el otro.</p>
<h3>Confundirlo con más de 2,5 goles</h3>
<p>Un 3-0 es más de 2,5 pero «no» en ambos marcan, y un 1-1 es «sí» pero menos de 2,5. Son mercados distintos; los explicamos en la <a href="/guias/mas-menos-goles/">guía de más/menos goles</a>.</p>
<h3>Olvidar el contexto del partido</h3>
<p>En eliminatorias de copa, un equipo con ventaja de la ida puede salir a no encajar. Los datos de liga no siempre se trasladan igual.</p>

<h2>Cómo lo usamos en el método Sportia</h2>
<p>Publicamos ambos marcan solo si <b>los dos equipos cumplen el pick en al menos 7 de sus últimos 11</b> en su escenario y en 4 de los últimos 6, y si las medias del rival acompañan. Si el pick es «no», al menos uno de los dos tiene que quedarse a cero con frecuencia, con datos de casa y fuera por separado. El resto de filtros está en <a href="/metodo/">el método Sportia</a>.</p>"""))

    # ---------------- 4. Más/menos goles ----------------
    n_g, ok_g, u_g = _resumen(goles, fnum)
    out.append(dict(
        slug="mas-menos-goles", crumb="Más/menos goles",
        title="Más/menos goles en apuestas: qué es el 2,5 | Sportia",
        desc="Más/menos goles: apuestas a si habrá más o menos goles que una línea, como 2,5. Tabla de líneas, ejemplos reales del histórico y errores habituales.",
        h1='Más/menos <span class="accent">goles</span>: qué es el 2,5',
        faq=[("¿Qué significa más de 2,5 goles?", "Que se cobra si el partido acaba con 3 goles o más entre los dos equipos. Con 2 goles o menos, se pierde."),
             ("¿Por qué las líneas acaban en ,5?", "Para que no haya empate con la línea: no se pueden marcar 2,5 goles, así que siempre gana una de las dos opciones."),
             ("¿Qué pasa con líneas enteras como más de 2?", "Si hay exactamente 2 goles, se devuelve lo apostado. Son líneas asiáticas y funcionan como el hándicap asiático."),
             ("¿Cuentan los goles de la prórroga?", "No, salvo que la casa lo diga. Se cuenta el resultado de los 90 minutos más el descuento.")],
        related=["ambos-marcan", "handicap-asiatico"],
        body=f"""<p>Más/menos goles es apostar a si <b>el partido tendrá más o menos goles que una línea</b> fijada por la casa. La más común es 2,5: «más de 2,5» se cobra con 3 goles o más, y «menos de 2,5», con 2 o menos. Da igual quién los marque.</p>
{_tabla(["Línea", "«Más de» gana con…", "«Menos de» gana con…"],
        [["0,5", "1 gol o más", "0-0"], ["1,5", "2 goles o más", "0 o 1 gol"], ["2,5", "3 goles o más", "2 goles o menos"],
         ["3,5", "4 goles o más", "3 goles o menos"], ["4,5", "5 goles o más", "4 goles o menos"]])}
<p>Cuanto más alta es la línea, más difícil es el «más» y más fácil el «menos». La cuota se mueve en el mismo sentido: «más de 0,5» suele pagar muy poco, y «más de 4,5», mucho.</p>

<h2>Más/menos goles en picks reales</h2>
<p>Es el mercado que más publicamos. En el <a href="/historico/">histórico</a> van {len(goles)} picks de goles{f", con {ok_g} aciertos en {n_g} resueltos y <b>{fnum(u_g, sign=True)} u</b>" if n_g else ""}:</p>
{_picks(goles, fnum, e)}
<p>El Girona - Alavés acabó 0-3: tres goles, justo por debajo de la línea de 3,5. El Reus - Real Sociedad acabó 1-2: tres goles, justo por encima de 2,5. Con estas líneas, un gol decide el pick.</p>

<h2>Cómo elegir la línea</h2>
<p>La línea sale de cuántos goles hay en los partidos de cada equipo, no de cuántos marca. Un equipo que gana 1-0 cada semana está en partidos de menos de 2,5 aunque gane siempre.</p>
<p>Para cada línea, lo que hay que contar es en cuántos de los últimos 11 partidos del local en casa y del visitante fuera se pasó o no se llegó a esa cifra. Si los dos están en 8 de 11 con «menos de 2,5», el dato es sólido. Si uno está en 8 y el otro en 4, no.</p>
<p>La cuota también ayuda a elegir. «Menos de 3,5» suele pagar alrededor de 1,30-1,40, y «menos de 2,5», alrededor de 1,80-2,00. Con el mismo partido, bajar la línea sube la cuota y el riesgo.</p>

<h2>Errores habituales con los goles</h2>
<h3>Fijarse solo en los goles a favor</h3>
<p>Un partido tiene dos equipos. Si el local marca 2 por partido pero el visitante casi no encaja fuera, el «más de 2,5» se queda cojo.</p>
<h3>Ir a «más de 0,5» o «menos de 4,5» por la seguridad</h3>
<p>Son líneas que casi siempre aciertan y casi nunca pagan. Un solo fallo a cuota 1,10 se come el beneficio de diez aciertos.</p>
<h3>Confundirlo con ambos marcan</h3>
<p>Un 3-0 es «más de 2,5» pero «no» en ambos marcan. Si te interesa que marquen los dos, mira la <a href="/guias/ambos-marcan/">guía de ambos marcan</a>.</p>

<h2>Cómo lo usamos en el método Sportia</h2>
<p>Un pick de goles se publica solo si <b>los dos equipos cumplen la línea en al menos 7 de sus últimos 11</b> en su escenario y en 4 de los últimos 6, y si las medias de goles de la temporada y de los últimos 6 apuntan al mismo lado. Además, la cuota tiene que pagar al menos 5 puntos más de lo que dicen los datos. Los cuatro filtros están en <a href="/metodo/">el método Sportia</a>.</p>"""))

    # ---------------- 5. Hándicap asiático ----------------
    G, M, P = '<span class="pos">Gana</span>', "Medio gana, medio se devuelve", "Pierde"
    out.append(dict(
        slug="handicap-asiatico", crumb="Hándicap asiático",
        title="Hándicap asiático: qué es y cómo funciona | Sportia",
        desc="Hándicap asiático: ventaja o desventaja de goles que elimina el empate. Tabla con las líneas 0, −0,25, −0,5, −0,75, −1 y −1,5, ejemplos y errores habituales.",
        h1='Hándicap <span class="accent">asiático</span>: qué es y cómo funciona',
        faq=[("¿Qué es el hándicap asiático 0?", "Es apostar a un equipo con el empate devuelto: si gana, cobras; si empata, recuperas lo apostado; si pierde, pierdes."),
             ("¿Qué significa hándicap −0,75?", "Que la mitad de la apuesta va a −0,5 y la otra mitad a −1. Si tu equipo gana por 1 gol, cobras la mitad y te devuelven la otra mitad."),
             ("¿En qué se diferencia del hándicap europeo?", "El europeo usa números enteros y el empate con el hándicap es un resultado más, con su propia cuota. El asiático lo elimina con devoluciones o medias líneas."),
             ("¿Es mejor el hándicap asiático que el 1X2?", "No es mejor ni peor: reparte el riesgo de otra forma. Paga menos que la victoria simple cuando te protege del empate, y más cuando te exige ganar por más.")],
        related=["mas-menos-goles", "que-es-una-cuota"],
        body=f"""<p>El hándicap asiático <b>da una ventaja o una desventaja de goles a un equipo antes de empezar el partido</b> y elimina el empate como resultado. Con −1, tu equipo empieza perdiendo 0-1 en la apuesta; si la línea no deja ganador, se devuelve el dinero o la mitad.</p>
{_tabla(["Línea (a favor de tu equipo)", "Gana por 2 o más", "Gana por 1", "Empata", "Pierde"],
        [["0", G, G, "Se devuelve", P], ["−0,25", G, G, "Medio pierde, medio se devuelve", P], ["−0,5", G, G, P, P],
         ["−0,75", G, M, P, P], ["−1", G, "Se devuelve", P, P], ["−1,5", G, P, P, P], ["+0,5", G, G, G, P]])}
<p>Las líneas de cuarto (−0,25, −0,75) parten la apuesta en dos: la mitad va a la línea de arriba y la otra mitad a la de abajo. Por eso aparecen resultados de «medio gana» o «medio pierde».</p>

<h2>Un ejemplo con números</h2>
<p>Apuestas <b>100 € al local con hándicap −0,75 a cuota 1,90</b>. La apuesta se parte en 50 € a −0,5 y 50 € a −1:</p>
{_tabla(["Resultado", "50 € a −0,5", "50 € a −1", "Cobras", "Beneficio"],
        [["Gana 2-0", "95 €", "95 €", "190 €", '<span class="pos">+90 €</span>'],
         ["Gana 1-0", "95 €", "50 € (devuelto)", "145 €", '<span class="pos">+45 €</span>'],
         ["Empata 1-1", "0 €", "0 €", "0 €", '<span class="neg">−100 €</span>']])}
<p>Con −0,75 cobras algo aunque tu equipo gane por la mínima, pero menos que si gana por dos. A cambio, la cuota es más alta que la de la victoria simple.</p>
<p>Si en vez de −0,75 hubieras ido a −0,25 y el partido acaba en empate, perderías 50 € y recuperarías los otros 50 €: <b>−50 €</b> en lugar de −100 €.</p>

<h2>Para qué sirve el hándicap asiático</h2>
<p>Sirve para ajustar el riesgo a lo que dicen los datos:</p>
<ul><li><b>Con 0 o −0,25</b> te cubres del empate cuando ves ganador pero el partido puede atascarse.</li>
<li><b>Con −1 o −1,5</b> sacas cuota a un favorito claro que suele ganar por varios goles.</li>
<li><b>Con +0,5 o +1</b> apuestas a que un equipo no pierde, o no pierde por mucho.</li></ul>
<p>La línea correcta depende de por cuánto gana o pierde cada equipo, no solo de si gana. Ahí entran los marcadores de los últimos 11.</p>

<h2>Errores habituales con el hándicap asiático</h2>
<h3>Confundir −0,75 con −1</h3>
<p>Con −1 y victoria por 1 gol, te devuelven todo. Con −0,75, cobras la mitad y te devuelven la otra mitad. Parece poco, pero son 45 € de diferencia en una apuesta de 100 € a 1,90.</p>
<h3>Mirar las victorias y no los márgenes</h3>
<p>Un equipo que gana 8 de 11 en casa, pero 6 de ellos por 1-0, es mal candidato para −1,5. El hándicap pide goles de diferencia.</p>
<h3>Olvidar que el empate cambia según la línea</h3>
<p>Con −0,5, el empate pierde. Con 0, se devuelve. Con +0,5, gana. Antes de apostar hay que saber qué pasa con el empate en esa línea concreta.</p>

<h2>Cómo encaja en el método Sportia</h2>
<p>Todavía no hemos publicado ningún hándicap asiático en el <a href="/historico/">histórico</a>. Cuando lo hagamos, pasará los mismos filtros que cualquier pick: <b>7 de 11 y 4 de 6 en los dos equipos</b>, medias que acompañen y 5 puntos de ventaja sobre la cuota. En hándicap, lo que se cuenta es en cuántos partidos se cumple la diferencia de goles de la línea. Los filtros están en <a href="/metodo/">el método Sportia</a>.</p>"""))

    # ---------------- 6. xG ----------------
    out.append(dict(
        slug="que-es-el-xg", crumb="Qué es el xG",
        title="Qué es el xG (goles esperados) en fútbol | Sportia",
        desc="Qué es el xG o goles esperados: la probabilidad de que cada disparo acabe en gol. Cómo se calcula, cómo se lee en un partido, para qué sirve y sus límites.",
        h1='Qué es el <span class="accent">xG</span> (goles esperados)',
        faq=[("¿Qué significa xG 1,5?", "Que, por las ocasiones que tuvo, lo normal habría sido marcar un gol y medio. No es una predicción: es una medida de lo que generó."),
             ("¿Cuánto xG tiene un penalti?", "Alrededor de 0,76-0,79, según el proveedor de datos: se marcan unas tres de cada cuatro veces."),
             ("¿El xG sirve para apostar?", "Ayuda a ver si un equipo ha tenido suerte o mala suerte con su marcador, pero no basta solo. Los marcadores reales y el contexto también cuentan."),
             ("¿Por qué distintas webs dan xG distintos?", "Porque cada proveedor usa su propio modelo: datos, variables y partidos diferentes. Hay que comparar xG del mismo proveedor.")],
        related=["mas-menos-goles", "ambos-marcan"],
        body=f"""<p>El xG o goles esperados es <b>la probabilidad de que un disparo acabe en gol</b>, calculada con miles de disparos parecidos. Un remate con 0,30 xG entra 3 de cada 10 veces. Sumando el xG de todos los disparos de un equipo sabes cuántos goles «mereció» por sus ocasiones.</p>
{_tabla(["Tipo de ocasión", "xG aproximado", "Se marca…"],
        [["Penalti", "0,76-0,79", "unas 3 de cada 4 veces"], ["Mano a mano con el portero", "0,30-0,40", "1 de cada 3"],
         ["Remate dentro del área tras un centro", "0,05-0,15", "1 de cada 10"], ["Disparo desde fuera del área", "0,02-0,05", "1 de cada 30"]])}
<p>Los valores cambian según el proveedor de datos y la jugada. Lo importante es el orden: un penalti vale como diez disparos lejanos.</p>

<h2>Cómo se lee el xG de un partido</h2>
<p>Un partido que acaba 1-0 con un xG de 0,4 para el ganador y 2,3 para el perdedor dice que el marcador engaña: el perdedor tuvo ocasiones para marcar dos goles y el ganador aprovechó la única que tuvo.</p>
<p>Si eso se repite durante semanas, el equipo que gana sin generar acabará pagándolo, y el que genera sin marcar empezará a meterlas. Esa diferencia entre goles y xG es lo que busca quien usa el dato.</p>

<h2>Cómo se calcula el xG</h2>
<p>Cada proveedor tiene su modelo, pero todos miran variables parecidas:</p>
<ul><li><b>Distancia y ángulo</b> del disparo respecto a la portería.</li>
<li><b>Parte del cuerpo</b>: con el pie entra más que de cabeza.</li>
<li><b>Tipo de jugada</b>: contraataque, centro, balón parado o penalti.</li>
<li><b>Presión</b>: defensas y portero entre el balón y la portería, si el modelo lo tiene.</li></ul>
<p>Con esas variables, el modelo busca miles de disparos parecidos y mira cuántos acabaron en gol. Ese porcentaje es el xG del disparo.</p>

<h2>Para qué sirve y para qué no</h2>
<p>El xG sirve para separar el rendimiento de la suerte en una muestra larga. En un solo partido dice poco: un equipo puede generar 2,5 xG y perder 1-0 sin que nadie haya hecho nada mal.</p>
<p>Tampoco mide todo lo que pasa en un partido. Una jugada que acaba sin disparo vale 0 xG, aunque fuera la mejor ocasión del día.</p>

<h2>Errores habituales con el xG</h2>
<h3>Usarlo con un solo partido</h3>
<p>Un xG de 3,0 en una jornada puede ser un rival con diez jugadores o un día raro. Hacen falta varios partidos para sacar conclusiones.</p>
<h3>Mezclar proveedores</h3>
<p>Cada modelo da números distintos para el mismo partido. Comparar el xG de un equipo en una web con el de otro equipo en otra web no sirve.</p>
<h3>Creer que el xG predice el resultado</h3>
<p>El xG mide lo que pasó. Para el próximo partido hay que añadir el rival, el escenario y el momento de cada equipo.</p>

<h2>El xG y el método Sportia</h2>
<p>El <a href="/metodo/">método Sportia</a> no usa el xG en sus filtros: trabaja con <b>goles, córners y tarjetas reales</b> de los últimos 11 partidos de cada equipo en su escenario, la forma de los últimos 6 y las medias de la temporada. Para mercados como <a href="/guias/mas-menos-goles/">más/menos goles</a>, lo que se cobra es el marcador, no el xG.</p>
<p>Eso sí, el xG es un buen complemento si quieres revisar un pick por tu cuenta: si un equipo lleva semanas marcando mucho más de lo que genera, es una señal para ir con cuidado.</p>"""))
    return out


# ---------------- Ampliaciones con datos que se recalculan cada día ----------------
def _antes_de_sportia(body, extra):
    """Mete `extra` justo antes de la última sección (la de «cómo lo usamos en Sportia»)."""
    i = body.rfind("<h2>")
    return body[:i] + extra + body[i:]


def ampliar(out, ligas, s, done, fnum, e, fecha_larga):
    """ligas: {nombre: partidos} (hubs.partidos). Añade secciones y FAQ a las guías ya creadas."""
    import contenido as C
    import datetime as dt
    hoy = dt.date.today()
    g = {x["slug"]: x for x in out}
    st = {n: C.temporadas(ms, hoy) for n, ms in ligas.items() if ms}
    st = {n: v for n, v in st.items() if v[0]}
    pc = lambda v: f"{fnum(v, 1)} %"
    temp = C.nombre_temporada(next(iter(st.values()))[2]) if st else ""

    # ---- Gestión del bank ----
    b = g.get("gestion-del-bank")
    if b:
        kelly = (1.80 * 0.61 - 1) / 0.80 * 100
        x = f"""<h2>Tres formas de gestionar el bank: fija, porcentual y Kelly</h2>
<p>Hay tres sistemas habituales. Cambian en <b>cómo se calcula lo que apuestas</b> en cada pick; las reglas de arriba valen para los tres.</p>
{_tabla(["Sistema", "Cómo funciona", "A favor", "En contra"],
        [["Stake fijo", "La unidad vale siempre lo mismo, pase lo que pase", "Muy fácil de seguir", "No se adapta: en una mala racha arriesgas lo mismo con menos bank"],
         ["Porcentual", "La unidad es un % del bank y se recalcula cada mes", "Se encoge sola cuando el bank baja", "Hay que recalcular y apuntarlo"],
         ["Criterio de Kelly", "Apuestas un % según la ventaja sobre la cuota", "En teoría, el que más hace crecer el bank", "Exige saber la probabilidad real y pide stakes muy altos"]])}
<p>Kelly se calcula así: (cuota × probabilidad − 1) / (cuota − 1). Con una cuota de 1,80 y un 61 % de probabilidad, sale un <b>{fnum(kelly, 1)} % del bank</b> en una sola apuesta. Es demasiado: si la probabilidad estaba mal calculada por poco, el bank sufre mucho.</p>
<p>Por eso quien usa Kelly apuesta solo una fracción, como un cuarto (aquí, un {fnum(kelly / 4, 1)} %). Para la mayoría, el sistema <b>porcentual del 1-2 %</b> es el más sensato: es simple y protege el bank sin pensar.</p>
"""
        if s["picks"]:
            fin, caida = C.bank_simulado(s, fnum)
            desde = fecha_larga(min(r["fecha"] for r in done))
            x += f"""<h2>El bank de Sportia, en números</h2>
<p>Si hubieras seguido todos los picks de Sportia desde el {desde} con un bank de <b>100 u</b> (unidades del 1 %), hoy tendrías <b class="{'pos' if fin >= 100 else 'neg'}">{fnum(fin)} u</b>. {f"La mayor caída desde un máximo, al cierre de cada día, ha sido de {fnum(caida)} u." if caida > 0 else "De momento, ningún día ha cerrado por debajo del máximo anterior: las rachas malas llegarán, y para eso está el bank."}</p>
<p>Este dato se actualiza cada día con el <a href="/historico/">histórico</a>. Con {s['picks']} picks resueltos todavía es una muestra corta: lo importante no es el número de hoy, sino que el bank aguante cuando lleguen las rachas malas.</p>
"""
        x += f"""<h2>Qué hacer en una mala racha</h2>
<p>Lo primero es <b>no cambiar nada en caliente</b>: ni subir el stake ni buscar partidos para recuperar. Lo segundo, tener decidido de antemano cuándo parar.</p>
<ul><li><b>Pon un límite de pérdida mensual</b>, por ejemplo el 20 % del bank. Si lo tocas, paras hasta el mes siguiente.</li>
<li><b>Revisa el registro</b>: si los fallos están dentro de lo normal para esas cuotas, el plan sigue; si has roto alguna regla, el problema no son los picks.</li>
<li><b>Usa los límites de depósito</b> de tu casa de apuestas. Todas las casas con licencia en España están obligadas a ofrecerlos.</li></ul>
<p>Si la racha te afecta fuera de las apuestas, para. Puedes pedir la autoprohibición en el Registro General de Interdicciones de Acceso al Juego (RGIAJ) desde <a href="https://www.ordenacionjuego.es">ordenacionjuego.es</a>.</p>

<h2>Cómo apuntar tus apuestas</h2>
<p>Basta una hoja de cálculo con <b>siete columnas</b>: fecha, partido, mercado, cuota, stake, resultado y unidades. Es lo mismo que publicamos en nuestro histórico.</p>
<p>Con eso ya puedes calcular lo único que importa a largo plazo: el <b>yield</b>, que es el beneficio dividido entre todo lo apostado. Un 60 % de acierto puede dar pérdidas si las cuotas son bajas; el yield no engaña.</p>
"""
        b["body"] = _antes_de_sportia(b["body"], x)
        b["faq"].append(("¿Qué es el criterio de Kelly?", "Una fórmula que calcula qué porcentaje del bank apostar según la ventaja sobre la cuota: (cuota × probabilidad − 1) / (cuota − 1). Suele dar stakes muy altos, por eso se usa una fracción."))
        b["faq"].append(("¿Qué hago si llevo varios fallos seguidos?", "No subas el stake. Comprueba que has seguido tus reglas y respeta tu límite de pérdida mensual. Si lo has tocado, para hasta el mes siguiente."))

    # ---- Stake ----
    sk = g.get("que-es-el-stake")
    if sk:
        x = f"""<h2>Stake y cuota: el acierto que necesitas para no perder</h2>
<p>El stake dice cuánto arriesgas; la cuota, cuántas veces tienes que acertar para no perder. Por eso <b>a cuotas bajas un stake alto castiga mucho cada fallo</b>:</p>
{_tabla(["Cuota", "Acierto necesario", "Con stake 4: un acierto suma", "Un fallo resta"],
        [[fnum(c), f"{fnum(100 / c, 1)} %", f'<span class="pos">{fnum(4 * (c - 1), sign=True)} u</span>', '<span class="neg">−4,00 u</span>'] for c in (1.35, 1.50, 1.80, 2.00, 2.20)])}
<p>A cuota 1,35, un fallo con stake 4 se come casi tres aciertos. Es una de las razones por las que no publicamos cuotas de 1,35 o menos salvo excepción.</p>

<h2>Stake fijo o variable</h2>
<p>Con <b>stake fijo</b> todos los picks llevan lo mismo, por ejemplo 2 u. Es lo más simple y evita errores, pero trata igual un pick muy claro que uno justo.</p>
<p>Con <b>stake variable</b>, como el de Sportia, cada pick lleva más o menos según lo que dicen los datos. Solo funciona si la escala es corta y el criterio no cambia con el humor del día.</p>
"""
        sk["body"] = _antes_de_sportia(sk["body"], x)
        sk["faq"].append(("¿Qué diferencia hay entre stake y unidad?", "La unidad es cuánto dinero vale 1 u (en Sportia, 100 €). El stake es cuántas unidades lleva un pick concreto: stake 3/10 son 3 unidades."))

    # ---- Ambos marcan ----
    am = g.get("ambos-marcan")
    if am and st:
        filas = []
        for n, (a, p, d) in st.items():
            eq = C.equipos_temporada(ligas[n], d)
            top = max(eq.items(), key=lambda kv: (kv[1]["btts"] / kv[1]["n"], kv[0])) if eq else None
            low = min(eq.items(), key=lambda kv: (kv[1]["btts"] / kv[1]["n"], kv[0])) if eq else None
            filas.append([f"<b>{e(n)}</b>", pc(a["btts"]), pc(p["btts"]) if p else "—",
                          f'{e(top[0])} ({top[1]["btts"]} de {top[1]["n"]})' if top else "—", f'{e(low[0])} ({low[1]["btts"]} de {low[1]["n"]})' if low else "—"])
        x = f"""<h2>Ambos marcan en LaLiga y la Premier esta temporada</h2>
<p>Este es el porcentaje de partidos con gol de los dos equipos en la temporada {temp}, comparado con la anterior, y los equipos que más y menos lo dan en sus partidos. Se actualiza cada día.</p>
{_tabla(["Liga", temp, "Temporada pasada", "Más «sí»", "Más «no»"], filas)}
<p>La media de la liga es solo el punto de partida. Para un pick hace falta que los dos equipos del partido estén muy por encima (para el «sí») o muy por debajo (para el «no») en su escenario.</p>

<h2>Variantes de ambos marcan</h2>
<p>Las casas ofrecen combinaciones del mercado que pagan más porque piden más:</p>
{_tabla(["Variante", "Se cobra si…"],
        [["Ambos marcan y más de 2,5", "Marcan los dos y hay 3 goles o más: un 1-1 no vale"],
         ["Ambos marcan y gana el local", "Marcan los dos y gana el local: 2-1, 3-1, 3-2…"],
         ["Ambos marcan en la primera parte", "Los dos marcan antes del descanso"],
         ["Ambos marcan en las dos partes", "Los dos marcan en la primera y también en la segunda"]])}
<p>Cada condición extra sube la cuota y baja la probabilidad. Solo merece la pena si los datos respaldan las dos condiciones por separado.</p>
"""
        am["body"] = _antes_de_sportia(am["body"], x)

    # ---- Más/menos goles ----
    mm = g.get("mas-menos-goles")
    if mm and st:
        x = f"""<h2>Cuántos goles hay en LaLiga y la Premier</h2>
<p>El porcentaje de partidos que supera cada línea en la temporada {temp}. Sirve para saber de qué base parte la cuota en cada liga:</p>
{_tabla(["Liga", "Goles por partido", "Más de 1,5", "Más de 2,5", "Más de 3,5"],
        [[f"<b>{e(n)}</b>", fnum(a["goles"]), pc(a["o15"]), pc(a["o25"]), pc(a["o35"])] for n, (a, p, d) in st.items()])}
<p>Cuando una liga supera el 50 % de «más de 2,5», el «menos» se paga más alto, pero eso no lo convierte en buena apuesta: lo que decide son los dos equipos del partido. Los datos de cada uno están en los hubs de <a href="/pronosticos/laliga/">LaLiga</a> y la <a href="/pronosticos/premier-league/">Premier League</a>.</p>

<h2>Líneas asiáticas de goles: 2,25 y 2,75</h2>
<p>Las líneas de cuarto parten la apuesta en dos mitades, como en el <a href="/guias/handicap-asiatico/">hándicap asiático</a>. Así quedan según los goles del partido:</p>
{_tabla(["Línea", "2 goles", "3 goles", "4 goles o más"],
        [["Más de 2,25", "Medio pierde, medio se devuelve", "Gana", "Gana"],
         ["Más de 2,75", "Pierde", "Medio gana, medio se devuelve", "Gana"],
         ["Menos de 2,25", "Medio gana, medio se devuelve", "Pierde", "Pierde"],
         ["Menos de 2,75", "Gana", "Medio pierde, medio se devuelve", "Pierde"]])}
<p>Con 0 o 1 gol, el «menos» gana entero y el «más» pierde entero en las dos líneas. Sirven para cubrirse del resultado justo en la frontera; a cambio, pagan menos que la línea de 2,5 en el lado que te protege.</p>
"""
        mm["body"] = _antes_de_sportia(mm["body"], x)
        mm["faq"].append(("¿Qué significa más de 2,25 goles?", "Que la mitad de la apuesta va a más de 2 y la otra mitad a más de 2,5. Con 2 goles pierdes la mitad y te devuelven la otra; con 3 o más, ganas todo."))

    # ---- Hándicap asiático ----
    ha = g.get("handicap-asiatico")
    if ha:
        x = ""
        if st:
            x += f"""<h2>Cuántas veces gana el local por 2 goles o más</h2>
<p>Es el dato que separa un hándicap −0,5 de un −1,5. En la temporada {temp}:</p>
{_tabla(["Liga", "Local gana por 2+", "Local gana por 1", "Empate", "Gana el visitante"],
        [[f"<b>{e(n)}</b>", pc(a["local2"]), pc(a["local1"]), pc(a["empate"]), pc(a["visit"])] for n, (a, p, d) in st.items()])}
<p>{"Que el local gane por dos o más en menos de un tercio de los partidos" if max(a["local2"] for a, p, d in st.values()) < 100 / 3 else "Aun así, que el local gane por dos o más es menos habitual que cualquier otro resultado, y"} explica por qué el −1,5 paga tanto: hace falta un favorito muy claro y un rival que encaje fuera.</p>
"""
        x += f"""<h2>Hándicap asiático y hándicap europeo: diferencias</h2>
{_tabla(["", "Hándicap asiático", "Hándicap europeo"],
        [["Líneas", "Enteras, medias y de cuarto (−0,25, −0,75…)", "Solo enteras (−1, −2…)"],
         ["Empate con el hándicap", "Se devuelve el dinero o la mitad", "Es un resultado más, con su cuota"],
         ["Opciones", "Dos: un equipo u otro", "Tres: local, empate y visitante"],
         ["Para qué sirve", "Ajustar el riesgo al margen de victoria", "Apostar a un margen concreto"]])}
<p>Con el europeo −1, si tu equipo gana por 1 pierdes la apuesta, porque gana el «empate con hándicap». Con el asiático −1, te devuelven el dinero.</p>
"""
        ha["body"] = _antes_de_sportia(ha["body"], x)
    return out
