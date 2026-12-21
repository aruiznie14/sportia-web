"""Casas de apuestas: comparativa (/casas-de-apuestas/) y una ficha por casa (/casas-de-apuestas/<slug>/).

Reglas (Guía de redacción, «Ficha de casa de apuestas»):
- Solo operadores con licencia DGOJ, comprobada en el buscador oficial (fecha en LICENCIAS_COMPROBADAS).
- Datos sacados de la web oficial de cada casa o de nuestros datos. Nada de bonos.
- La sección «Nuestra prueba», la nota y el bloque de la app solo salen cuando existe CASAS[i]["prueba"]
  con datos reales (fecha, importes y tiempos). Hasta entonces la ficha no entra en el sitemap.
- Enlaces: si una casa tiene "afiliado", el botón lleva rel="sponsored nofollow" y la página muestra el aviso de comisión.
  Sin enlace de afiliado, el botón apunta a la web oficial con rel="nofollow".
"""
import datetime as dt, os

from hubs import NOMBRES, _fecha

LICENCIAS_COMPROBADAS = "21 de diciembre de 2026"
BUSCADOR_DGOJ = "https://www.ordenacionjuego.es/operadores-juego/operadores-licencia/operadores"
AVISO_COMISION = "Sportia puede recibir una comisión si te registras a través de algunos enlaces. No afecta a nuestros análisis."

# Prueba real de Alejandro. Formato (rellenar con los datos de verdad, nunca estimados):
# {"fecha": "2027-01-10", "registro_min": 6, "verificacion": "DNI por foto, validada en 3 h",
#  "deposito": {"importe": 20, "metodo": "Bizum", "tiempo": "al instante"},
#  "retirada": {"importe": 20, "metodo": "Transferencia", "pedida": "2027-01-11 10:05", "recibida": "2027-01-11 18:40", "horas": 8.6},
#  "soporte": "Chat: respuesta en 2 min a una duda sobre límites",
#  "app": ["Qué hace bien…", "Qué falla…"],
#  "notas": {"Cuotas": 8, "Mercados": 7.5, "Pagos": 8, "App": 7, "Atención": 6.5}}

CASAS = [
    {
        "slug": "winamax", "nombre": "Winamax", "web": "https://www.winamax.es", "afiliado": None, "prueba": None,
        # Datos reales de los correos de Winamax de Alejandro (cuenta abierta el 13-01-2026). Falta la retirada.
        "medido": {"fecha": "2026-01-13", "pasos": [("20:29", "Correo de bienvenida y confirmación de la cuenta"),
                                                     ("20:34", "Depósito confirmado, 5 minutos después"),
                                                     ("21:39", "Documentos validados, unos 70 minutos después del registro")]},
        "titular": "Winamax, S.A.", "empresa": "Winamax, S.A.",
        "sede": "Domicilio social en París (Rue de Grenelle, 136 bis) y representación en España en el Paseo de la Castellana, 39, Madrid",
        "licencias": "Licencias generales de Apuestas y Otros juegos y singulares de Apuestas deportivas de contrapartida y Póquer. "
                     "Winamax publica los tipos de licencia en el pie de su web, pero no los números de registro.",
        "deposito_min": None, "metodos": "Retirada: transferencia bancaria (IBAN), PayPal, Skrill y Neteller (comprobado en la app). Depósito: pendiente de nuestra prueba",
        "retirada_publicada": None,
        "app": "iPhone, iPad y Android · 4,6 sobre 5 en la App Store con 21.000 valoraciones, n.º 5 en Deportes (21-12-2026)",
        "veredicto": ["Es nuestra casa de referencia: la cuota de cada pick de Sportia sale de Winamax.",
                      "Licencia DGOJ como Winamax, S.A., con cuenta única para apuestas, póker y casino.",
                      "Pendiente de nuestra prueba con dinero real: retirada, tiempos y atención al cliente."],
        "pros": ["Es la casa que usamos para fijar la cuota de todos nuestros picks, así que el histórico se puede reproducir en ella.",
                 "Permite anular una apuesta en los 2 minutos siguientes a hacerla, hasta 5 veces cada 24 horas.",
                 "Revisa la documentación en 72 horas como máximo, según su propia FAQ.",
                 "Cuatro vías de cobro: transferencia a tu IBAN, PayPal, Skrill y Neteller.",
                 "Su app tiene un 4,6 sobre 5 en la App Store con 21.000 valoraciones y es la n.º 5 de Deportes."],
        "contras": ["No muestra los números de licencia en su web; hay que buscarlos en el registro de la DGOJ.",
                    "Hasta que envías el DNI o NIE no puedes retirar ni depositar más de 150 € en total. Se evita mandándolo nada más registrarte: a nosotros nos lo validaron en unos 70 minutos.",
                    "El cash out no se ofrece en mercados de goleadores, asistencias, tiros o pases, ni en apuestas con devolución si hay empate."],
        "intro": ["Winamax nació como sala de póker en Francia y en España opera con licencia de la DGOJ desde la empresa Winamax, S.A. "
                  "En Sportia es la casa de referencia: cuando publicamos un pick, la cuota que aparece en Telegram y en el "
                  "<a href=\"/historico/\">histórico</a> es la de Winamax en ese momento. Si Winamax no ofrece el mercado, usamos Codere o bwin."],
        "cuotas": ["Winamax afirma en su web que fue la casa con mejor cuota en el 37 % de los registros de un estudio de Odoxa sobre 2.594 partidos "
                   "de fútbol, tenis y baloncesto, entre septiembre y diciembre de 2023. Es un dato de la propia casa, de hace tres temporadas, y no lo hemos podido comprobar.",
                   "Lo que sí podemos enseñar es lo nuestro: {picks_txt}"],
        "mercados": ["Tiene apuestas antes del partido y en directo, combinadas y apuestas sistema, que agrupan varias combinadas en una jugada para cobrar aunque falle alguna selección.",
                     "Hay cash out, con límites: desaparece si una cuota se suspende, en combinadas exige que todas las selecciones sigan activas y no existe en mercados de jugador "
                     "(goleadores, asistencias, tiros, pases) ni en apuestas con devolución si hay empate. En directo, con las cuotas moviéndose, falla más a menudo.",
                     "Una función poco habitual: puedes anular una apuesta en los 2 minutos siguientes a validarla, hasta 5 veces en 24 horas. Sirve para corregir un error al teclear el importe.",
                     "Si una selección de una combinada se anula, cuenta como ganadora a cuota 1,00 y se recalcula la cuota total. El streaming lo revisaremos en la prueba."],
        "registro": ["Entra en winamax.es y pulsa «Registrarse».",
                     "Rellena tus datos personales con el mismo nombre y DNI o NIE que tu cuenta bancaria.",
                     "Activa la cuenta desde el email que te envían. Si no llega, mira en la carpeta de spam.",
                     "Envía una copia del DNI o NIE desde tu perfil o a soporte@winamax.es en el mismo momento. Sin ella no puedes retirar ni depositar más de 150 € en total; a nosotros nos la validaron en unos 70 minutos.",
                     "Fija tus límites de depósito antes del primer ingreso."],
        "faq": [("¿Winamax es legal en España?", "Sí. Winamax, S.A. figura en el buscador de operadores con licencia de la DGOJ con el dominio winamax.es y tiene licencia de apuestas deportivas de contrapartida."),
                ("¿Cuánto tarda Winamax en verificar la cuenta?", "Según su FAQ, un máximo de 72 horas desde que envías los documentos. Hasta entonces no puedes retirar ni depositar más de 150 € en total."),
                ("¿Se puede anular una apuesta en Winamax?", "Sí, en los 2 minutos siguientes a validarla, desde el historial de apuestas en curso. Como máximo 5 veces cada 24 horas."),
                ("¿Por qué Sportia usa las cuotas de Winamax?", "Porque necesitamos una sola casa de referencia para que el histórico sea comparable día a día. Si otra casa paga más en un pick, lo decimos.")],
        "fuentes": [("Pie legal de winamax.es", "https://www.winamax.es/apuestas-deportivas"), ("FAQ de Winamax", "https://www.winamax.es/poker/faq.php"),
                    ("Juego más seguro en Winamax", "https://www.winamax.es/respecto-a-winamax_proteccion-de-los-jugadores_juego-responsable")],
        "rg_url": "https://www.winamax.es/respecto-a-winamax_proteccion-de-los-jugadores_juego-responsable",
    },
    {
        "slug": "codere", "nombre": "Codere", "web": "https://www.codere.es", "afiliado": None, "prueba": None,
        "titular": "Codere Online, S.A.U.", "empresa": "Codere Online, S.A.U.",
        "sede": "Calle Pedro Navarro 9, 52006 Melilla",
        "licencias": "225-11/GA/A86346038/SGR (Apuestas), 223-11/GO/A86346038/SGR (Otros juegos), ADC/2014/001 (Apuestas deportivas de contrapartida), "
                     "AOC/2014/002, AHC/2014/002, MAZ/2015/032, RLT/2016/009 y BLJ/2016/007",
        "deposito_min": "10 € (1 € con transferencia rápida; sin mínimo por transferencia bancaria)",
        "metodos": "Visa, Mastercard, Bizum, PayPal, Skrill, Neteller, Paysafecard, MuchBetter, Rapid Transfer, transferencia rápida y transferencia bancaria",
        "retirada_publicada": "PayPal en 8 h como máximo; transferencia rápida en menos de 2 minutos con la mayoría de bancos; transferencia bancaria en 2-3 días laborables",
        "app": "iOS y Android",
        "veredicto": ["Opera en España desde 2008 y publica todos sus números de licencia DGOJ.",
                      "Publica once métodos de pago, con Bizum para depositar y retiradas por PayPal en 8 horas como máximo.",
                      "Es nuestra casa de reserva cuando Winamax no da el mercado. Pendiente de nuestra prueba con dinero real."],
        "pros": ["Depósito con Bizum, tarjeta, PayPal, monederos y transferencia, sin comisión por su parte.",
                 "Transferencia rápida para depositar desde 1 € y retirar en menos de 2 minutos con la mayoría de bancos, según la casa.",
                 "Atención por teléfono (91 343 29 50) y chat.",
                 "Publica sus ocho números de licencia y la empresa titular en el pie de la web."],
        "contras": ["Bizum sirve para depositar, pero no aparece entre los métodos de cobro.",
                    "Si tu primer depósito es con PayPal, también tendrás que cobrar por PayPal.",
                    "La primera retirada por transferencia bancaria exige un recibo donde salgan tu nombre y tu número de cuenta."],
        "intro": ["Codere es un grupo español de juego presencial que lleva desde 2008 en el juego online en España. La web la explota Codere Online, S.A.U., "
                  "con sede en Melilla. En nuestros picks es la primera alternativa: si Winamax no ofrece un mercado, la cuota publicada es la de Codere."],
        "cuotas": ["Todavía no tenemos una muestra propia de cuotas de Codere: nuestro sistema solo descarga las de Winamax. "
                   "Antes de dar una opinión sobre sus cuotas las compararemos en partidos reales de la semana."],
        "mercados": ["La parte deportiva tiene tres modos: apuestas antes del partido, en directo con cuotas que se actualizan en tiempo real y combinadas. "
                     "Cubre fútbol, baloncesto, tenis, automovilismo, boxeo y MMA, béisbol, fútbol americano y esports. "
                     "El cash out y el streaming los comprobaremos en la prueba."],
        "pagos": [("Visa / Mastercard", "10 €", "—"), ("Bizum", "10 €", "No disponible"), ("Transferencia rápida", "1 €", "20 € · menos de 2 min con la mayoría de bancos"),
                  ("PayPal", "10 €", "20 € · máximo 8 h (solo si depositaste con PayPal)"), ("Transferencia bancaria", "Sin mínimo · 1-3 días", "1 € · 2-3 días laborables"),
                  ("MuchBetter", "10 €", "20 € · al instante"), ("Paysafecard", "10 €", "No disponible"), ("Neteller / Skrill", "10 € (Neteller)", "—")],
        "registro": ["Entra en codere.es y pulsa el botón de registro.",
                     "Rellena tus datos con el mismo nombre y DNI o NIE que tu cuenta bancaria: Codere solo acepta tarjetas y monederos a tu nombre.",
                     "Verifica tu identidad; el acceso al juego real exige la verificación.",
                     "Fija tus límites de depósito en la sección de juego responsable.",
                     "Haz el primer depósito pensando en cómo quieres cobrar: si entras con PayPal, cobrarás por PayPal."],
        "faq": [("¿Codere es legal en España?", "Sí. Codere Online, S.A.U. figura en el buscador de la DGOJ con codere.es, codereapuestas.es y m.apuestas.codere.es, y tiene licencia de apuestas deportivas de contrapartida (ADC/2014/001)."),
                ("¿Se puede retirar con Bizum en Codere?", "No. En su página de cobros los métodos son transferencia rápida, PayPal, transferencia bancaria y MuchBetter. Bizum solo sirve para depositar."),
                ("¿Cuál es el depósito mínimo en Codere?", "10 € con la mayoría de métodos, 1 € con transferencia rápida y sin mínimo con transferencia bancaria.")],
        "fuentes": [("Depósitos en Codere", "https://www.codere.es/ayuda/deposito-online"), ("Cobros en Codere", "https://www.codere.es/ayuda/cobro-online"),
                    ("Pie legal de codere.es", "https://www.codere.es")],
        "rg_url": "https://www.codere.es/ayuda/juego-responsable",
    },
    {
        "slug": "bwin", "nombre": "bwin", "web": "https://www.bwin.es", "afiliado": None, "prueba": None,
        "titular": "ElectraWorks (Ceuta), S.A. (antes ElectraWorks (Malta) Plc), del grupo Entain", "empresa": "ElectraWorks (Ceuta), S.A.",
        "sede": "Ceuta",
        "licencias": "6-11/GA/N0461246A/SGR (Apuestas), 5-11/GO/N0461246A/SGR (Otros juegos), 10-11/ADC/N0461246A/SGR (Apuestas deportivas de contrapartida), "
                     "AOC/2021/026, MAZ/2014/014, 8-11/RLT/N0461246A/SGR, 9-11/BLJ/N0461246A/SGR y 11-11/POQ/N0461246A/SGR",
        "deposito_min": None,
        "metodos": "Visa, Mastercard, Maestro, Bizum, PayPal, Apple Pay, Google Pay, Paysafecard, Aircash Pay y transferencia bancaria",
        "retirada_publicada": None,
        "app": None,
        "veredicto": ["Licencia DGOJ desde 2011 a través de ElectraWorks, la empresa de Entain que también explota partycasino y partypoker.",
                      "{margen_veredicto}",
                      "Pendiente de nuestra prueba con dinero real: retirada, tiempos y atención al cliente."],
        "pros": ["Bizum integrado en el cajero: escribes el móvil y confirmas en la app del banco, sin salir de bwin.",
                 "Diez métodos de pago, con Apple Pay y Google Pay.",
                 "Publica sus ocho números de licencia y el titular en el pie de cada página.",
                 "Es la única de las tres cuyas cuotas podemos medir partido a partido con datos públicos."],
        "contras": ["{contra_margen}",
                    "Si no confirmas el Bizum en la app del banco en 4-7 minutos, el depósito se cancela y hay que repetirlo."],
        "intro": ["bwin es una de las marcas con más años en el mercado español regulado: sus licencias son de la primera hornada de 2011. "
                  "La explota ElectraWorks (Ceuta), S.A., del grupo británico Entain, que comparte licencias con partycasino.es y partypoker.es. "
                  "En nuestros picks es la segunda alternativa, después de Winamax y Codere."],
        "cuotas": [],
        "mercados": ["bwin tiene apuestas antes del partido y en directo, con su propia sección de reglas por deporte en la ayuda. "
                     "Los mercados concretos de fútbol, el cash out y el streaming los revisaremos en la prueba con cuenta real."],
        "registro": ["Entra en bwin.es y pulsa el botón de registro.",
                     "Rellena tus datos con el mismo nombre y DNI o NIE que tu cuenta bancaria.",
                     "Verifica tu cuenta con el documento de identidad cuando te lo pidan.",
                     "Fija tus límites de depósito en «Juego más seguro».",
                     "Si depositas con Bizum, ten abierta la app del banco: la confirmación llega como notificación."],
        "faq": [("¿bwin es legal en España?", "Sí. ElectraWorks Ceuta, S.A. figura en el buscador de la DGOJ con bwin.es, partycasino.es y partypoker.es, con licencia de apuestas deportivas de contrapartida 10-11/ADC/N0461246A/SGR."),
                ("¿Cómo se deposita con Bizum en bwin?", "Eliges Bizum en el cajero, escribes el móvil vinculado y el importe, y confirmas en la app del banco con huella, cara o PIN. Si tu banco usa clave Bizum, te lleva a una página externa."),
                ("¿Las cuotas de bwin son buenas?", "Lo medimos: la tabla de esta página compara su margen con el de Bet365 y la media del mercado en todos los partidos de LaLiga y la Premier de esta temporada.")],
        "fuentes": [("Pie legal de bwin.es", "https://www.bwin.es/es/sports"), ("Bizum en bwin", "https://help.bwin.es/es/general-information/payments/payment-methods/bizum"),
                    ("Datos de cuotas: football-data.co.uk", "https://www.football-data.co.uk/")],
        "rg_url": "https://help.bwin.es/es/general-information/responsible-gaming",
        "margen": "BW",
    },
]

# Operadores con licencia de apuestas deportivas de contrapartida en el buscador de la DGOJ (47 a 21-12-2026; uno sin web de juego).
OPERADORES_DGOJ = [
    ("888 Online Games España, S.A.", "888sport.es"), ("Artxibet 2022, S.A.", "kirolbet.es"), ("Banegras Unión, S.A.", "juegging.es"),
    ("Beatya Online, S.A.", "admiralbet.es"), ("Betfair International Spain, S.A.", "betfair.es"), ("Betway Spain, S.A.", "betway.es"),
    ("Casino Barcelona Interactivo, S.A.", "casinobarcelona.es"), ("Casino Marbella Interactive, S.A.", "marcaapuestas.es"), ("Casumo Spain, PLC", "casumo.es"),
    ("Codere Online, S.A.U.", "codere.es"), ("Comar Inversiones, S.A.", "casinogranvia.es"), ("Digital Distribution Management Ibérica, S.A.", "bet777.es"),
    ("DZBT Deportes, S.A.", "daznbet.es"), ("Ebingo Online España, S.A.", "ebingo.es"), ("Efbet, PLC", "efbet.es"), ("Ekasa Apuestas Online, S.A.", "retabet.es"),
    ("ElectraWorks Ceuta, S.A.", "bwin.es"), ("ESGaming, S.A.U.", "casinogranmadridonline.es"), ("Estrella Sol Interactive, S.A.", "sol.es"),
    ("Eurasia Solutions, PLC", "dafabet.es"), ("Euroapuestas Online, S.A.U.", "paston.es"), ("Eurobox, S.A.", "tonybet.es"),
    ("Games Spain Operations, S.A.", "monopolycasino.es"), ("Gamesys Spain, S.A.", "botemania.es"), ("Giga Game Online, S.A.", "pauseandplaybet.es"),
    ("Golden Park Games, S.A.", "goldenpark.es"), ("Hillside New Media Malta, PLC", "bet365.es"), ("Iberix Gaming, S.A.U.", "betinia.es"),
    ("Interwetten España, PLC", "interwetten.es"), ("LeoEsp, S.A.", "leovegas.es"), ("Luckia Games, S.A.", "luckia.es"), ("MRG Spain, PLC", "mrgreen.es"),
    ("Murciapuesta Online, S.A.", "aupabet.es"), ("Paf Games, S.A.", "paf.es"), ("Première Megaplex, PLC", "betsson.es"), ("Rank Digital Ceuta, S.A.", "yosports.es"),
    ("RFranco Digital, S.A.U.", "yaasscasino.es"), ("Sportium Apuestas Digital, S.A.", "sportium.es"), ("Suertia Interactiva, S.A.", "olybet.es"),
    ("TSG Interactive Spain, S.A.", "pokerstarssports.es"), ("Veramatic Online, S.A.", "jokerbet.es"), ("Versus Online, S.A.", "versus.es"),
    ("Wagerfair, S.A.", "1xbet.es"), ("WHG Ceuta, S.A.", "williamhill.es"), ("Winamax, S.A.", "winamax.es"), ("ZEbetting y Gaming España, S.A.", "zebet.es"),
]


# ---------------- datos de cuotas (football-data.co.uk) ----------------
LIGAS = [("SP1", "LaLiga"), ("E0", "Premier League")]
CASAS_MARGEN = [("B365", "Bet365"), ("BW", "bwin"), ("Avg", "Media del mercado"), ("Max", "Mejor cuota del mercado")]


def _f(x):
    try:
        v = float(x)
        return v if v > 1 else None
    except (TypeError, ValueError):
        return None


def margenes(root, hoy):
    """Margen medio 1X2 (cuotas de cierre) por casa y liga en la temporada actual, y partidos de los últimos 8 días."""
    import csv
    d = os.path.join(root, "data", "ligas")
    y = hoy.year if hoy.month >= 7 else hoy.year - 1
    tem = f"{y % 100:02d}{(y + 1) % 100:02d}"
    res, recientes = {}, []
    for code, liga in LIGAS:
        fn = os.path.join(d, f"{code}_{tem}.csv")
        if not os.path.exists(fn):
            continue
        rows = list(csv.DictReader(open(fn, encoding="utf-8-sig")))
        for c, _ in CASAS_MARGEN:
            ms = []
            for r in rows:
                o = [_f(r.get(f"{c}C{x}")) for x in "HDA"]
                if all(o):
                    ms.append(sum(1 / v for v in o) - 1)
            if ms:
                res.setdefault(liga, {})[c] = (sum(ms) / len(ms), len(ms))
        for r in rows:
            f = _fecha(r.get("Date", ""))
            o = {c: [_f(r.get(f"{c}C{x}")) for x in "HDA"] for c, _ in CASAS_MARGEN}
            if f and (hoy - f).days <= 8 and all(o["B365"]) and all(o["BW"]) and all(o["Max"]):
                recientes.append({"f": f, "liga": liga, "h": NOMBRES.get(r["HomeTeam"], r["HomeTeam"]),
                                  "a": NOMBRES.get(r["AwayTeam"], r["AwayTeam"]), "res": f'{r.get("FTHG")}-{r.get("FTAG")}', "o": o})
    recientes.sort(key=lambda m: (m["f"], m["h"]), reverse=True)
    return res, recientes


def _pct(x, fnum):
    return fnum(x * 100, 1) + " %"


def tabla_margenes(res, fnum):
    if not res:
        return ""
    ligas = list(res)
    head = "".join(f"<th>{l}</th>" for l in ligas)
    filas = ""
    for c, n in CASAS_MARGEN:
        if not any(c in res[l] for l in ligas):
            continue
        filas += f"<tr><td>{n}</td>" + "".join(f"<td>{_pct(res[l][c][0], fnum) if c in res[l] else '—'}</td>" for l in ligas) + "</tr>"
    nps = " y ".join(f"{res[l]['BW'][1]} de {l}" for l in ligas if "BW" in res[l])
    return (f'<table class="tbl"><thead><tr><th>Margen 1X2 de cierre</th>{head}</tr></thead><tbody>{filas}</tbody></table>'
            f'<p style="font-size:14px;color:var(--lav)">Media de los partidos con cuota de bwin de esta temporada ({nps}). Cuanto más bajo, mejor para ti. '
            'Fuente: <a href="https://www.football-data.co.uk/">football-data.co.uk</a>, actualizado cada día.</p>')


def tabla_partidos(rec, fnum, n=8):
    if not rec:
        return ""
    filas = ""
    for m in rec[:n]:
        celdas = []
        for i, x in enumerate("1X2"):
            b, w, mx = m["o"]["B365"][i], m["o"]["BW"][i], m["o"]["Max"][i]
            celdas.append(f"<td>{x}: <b>{fnum(w)}</b> · {fnum(b)} · {fnum(mx)}</td>")
        filas += f"<tr><td>{m['f'].strftime('%d/%m')} · {m['h']} - {m['a']} ({m['res']})</td>{''.join(celdas)}</tr>"
    return ('<table class="tbl"><thead><tr><th>Partido</th><th>Local</th><th>Empate</th><th>Visitante</th></tr></thead>'
            f'<tbody>{filas}</tbody></table><p style="font-size:14px;color:var(--lav)">Cuotas de cierre: <b>bwin</b> · Bet365 · mejor cuota del mercado.</p>')


# ---------------- páginas ----------------
def _boton(c, e):
    if c.get("afiliado"):
        return f'<a class="btn" href="{e(c["afiliado"])}" target="_blank" rel="sponsored nofollow noopener">Ir a {e(c["nombre"])}</a>'
    return f'<a class="btn" href="{e(c["web"])}" target="_blank" rel="nofollow noopener">Web oficial de {e(c["nombre"])}</a>'


def _nota(p):
    if not p or not p.get("notas"):
        return None
    v = list(p["notas"].values())
    return sum(v) / len(v)


def publicable(c):
    """Una ficha entra en el sitemap solo con la prueba real hecha."""
    return bool(c.get("prueba"))


def sitemap_urls():
    return [f"casas-de-apuestas/{c['slug']}/" for c in CASAS if publicable(c)]


RG = ("<p>Todas las casas con licencia en España están obligadas a ofrecer las mismas herramientas básicas, y conviene usarlas desde el primer día:</p><ul>"
      "<li><b>Límites de depósito</b> diarios, semanales y mensuales. Bajarlos es inmediato; subirlos tiene plazos y controles.</li>"
      "<li><b>Autoexclusión</b> temporal en la propia casa.</li>"
      "<li><b>Registro de actividad</b>: lo que has depositado, apostado y retirado.</li>"
      "<li><b>RGIAJ</b>: la inscripción en el <a href=\"https://www.ordenacionjuego.es/participantes-juego/juego-responsable/rgiaj\">Registro General de Interdicciones de Acceso al Juego</a> te bloquea en todas las casas con licencia a la vez.</li></ul>"
      "<p>Si notas que apuestas más de lo previsto o para recuperar lo perdido, para. Hay ayuda gratuita en <a href=\"https://www.juegoseguro.es\">juegoseguro.es</a> y en nuestra página de <a href=\"/juego-responsable/\">juego responsable</a>.</p>")


def construir(page, rows, done, fnum, e, fecha_larga, byline, SITE, AUTHOR, ROOT):
    hoy = dt.date.today()
    res, rec = margenes(ROOT, hoy)
    wmx = [r for r in done if r.get("casa") == "winamax.es"]
    picks_txt = (f"de los {len(done)} picks resueltos de nuestro <a href=\"/historico/\">histórico</a>, {len(wmx)} se publicaron con cuota de Winamax, "
                 f"con una cuota media de {fnum(sum(r['cuota_f'] for r in wmx) / len(wmx))}. Cuando tengamos una muestra suficiente compararemos esas cuotas con las de otras casas en los mismos partidos."
                 if wmx else "todos nuestros picks se publican con la cuota de Winamax.")

    def margen_txt(casa, ref):
        if not res:
            return "sin datos", ""
        vals = [(res[l][casa][0], res[l][ref][0]) for l in res if casa in res[l] and ref in res[l]]
        if not vals:
            return "sin datos", ""
        a = sum(v[0] for v in vals) / len(vals); b = sum(v[1] for v in vals) / len(vals)
        dif = (a - b) * 100
        if abs(dif) < 0.15:
            return "a la par con", ""
        return ("por encima de" if dif > 0 else "por debajo de"), fnum(abs(dif), 1)

    # ---------- fichas ----------
    tarjetas = []
    for c in CASAS:
        url = f"casas-de-apuestas/{c['slug']}/"
        p = c.get("prueba")
        nota = _nota(p)
        fmt = {"picks_txt": picks_txt}
        if c.get("margen"):
            v1, d1 = margen_txt("BW", "B365")
            v2, d2 = margen_txt("BW", "Avg")
            def comp(v, d, quien):
                if not d:
                    return "a la par " + quien.replace("del de", "con el de").replace("de la media", "con la media")
                return f"{d} puntos {'por encima' if v == 'por encima de' else 'por debajo'} {quien}"
            fmt["margen_veredicto"] = (f"En LaLiga y la Premier su margen 1X2 queda {comp(v1, d1, 'del de Bet365')} y {comp(v2, d2, 'de la media del mercado')}. "
                                       "Lo medimos cada día con datos públicos.") if v1 != "sin datos" else "Medimos su margen cada día con datos públicos de LaLiga y la Premier."
            fmt["contra_margen"] = (f"Su margen medio es {d1} puntos más alto que el de Bet365 en LaLiga y la Premier."
                                    if v1 == "por encima de" else "Con los datos de esta temporada su margen no es más alto que el de Bet365.")
        T = lambda s: s.format(**fmt) if "{" in s else s
        ver = "".join(f"<li>{T(x)}</li>" for x in c["veredicto"])
        retirada = (f"{p['retirada']['horas']:.0f} h ({p['retirada']['metodo']}, {fnum(p['retirada']['importe'], 0)} €, probado el {fecha_larga(p['fecha'])})"
                    if p else "Pendiente de nuestra prueba" + (f". La casa publica: {c['retirada_publicada']}" if c.get("retirada_publicada") else ""))
        datos = [("Licencia DGOJ", f"Sí · {e(c['titular'])}"), ("Depósito mínimo", c["deposito_min"] or "Pendiente de nuestra prueba"),
                 ("Métodos de pago", c["metodos"] or "Pendiente de nuestra prueba"), ("Plazo de retirada probado", retirada),
                 ("App", c["app"] or "Pendiente de nuestra prueba"), ("Empresa", e(c["titular"]))]
        tabla = "".join(f"<tr><th style=\"position:static\">{k}</th><td>{v}</td></tr>" for k, v in datos)
        nota_html = (f'<p><b>Nota Sportia: {fnum(nota, 1)}/10</b> · ' + " · ".join(f"{k} {fnum(v, 1)}" for k, v in p["notas"].items()) + "</p>") if nota else \
            '<p><b>Nota Sportia:</b> la ponemos después de nuestra prueba con dinero real, como media de las notas parciales.</p>'
        aviso = f'<div class="box"><p>{AVISO_COMISION}</p></div>' if c.get("afiliado") else ""
        pend = "" if p else ('<div class="box warn"><p><b>Ficha en curso.</b> Ya tiene lo que hemos comprobado en la DGOJ y en la web oficial. '
                             'Falta la parte que no se puede escribir sin jugar: registro, depósito y retirada con dinero real, con fecha, importes y tiempos. '
                             'La añadiremos con la nota en cuanto hagamos la prueba.</p></div>')
        pros = "".join(f"<li>{T(x)}</li>" for x in c["pros"])
        contras = "".join(f"<li>{T(x)}</li>" for x in c["contras"])
        cuotas = "".join(f"<p>{T(x)}</p>" for x in c["cuotas"])
        if c.get("margen") and res:
            cuotas = ("<p>El margen es lo que la casa se queda: si sumas la probabilidad implícita de local, empate y visitante, el exceso sobre el 100 % es su ventaja "
                      "(lo explicamos en <a href=\"/guias/que-es-una-cuota/\">qué es una cuota</a>). Lo calculamos con las cuotas de cierre de todos los partidos de LaLiga y la Premier de esta temporada:</p>"
                      + tabla_margenes(res, fnum)
                      + (f"<p>Y así cerraron los partidos de los últimos días. La primera cifra es la de bwin; la última, la mejor que había en el mercado:</p>{tabla_partidos(rec, fnum)}" if rec else "")
                      + "<p>Traducido: con un margen de un punto más, por cada 100 € apostados a la larga se pierde alrededor de 1 € más. No decide una apuesta suelta, pero sí un año entero.</p>")
        pagos = ""
        if c.get("pagos"):
            pagos = ("<h2>Depósitos y retiradas</h2><p>Estos son los mínimos y plazos que publica la casa. Los tiempos reales los mediremos en la prueba.</p>"
                     '<table class="tbl"><thead><tr><th>Método</th><th>Depósito mínimo</th><th>Retirada: mínimo y plazo</th></tr></thead><tbody>'
                     + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in c["pagos"]) + "</tbody></table>"
                     "<p>La diferencia importante está en cobrar: Bizum y Paysafecard solo sirven para meter dinero, y PayPal solo para sacar si entraste por PayPal.</p>")
        prueba = ""
        if c.get("medido") and not p:
            m = c["medido"]
            prueba = (f"<h2>Lo que ya hemos medido</h2><p>Abrimos la cuenta el {fecha_larga(m['fecha'])}. Estos son los tiempos según los correos de la propia casa:</p><ul>"
                      + "".join(f"<li><b>{h}</b> · {e(t)}.</li>" for h, t in m["pasos"])
                      + "</ul><p>Para cobrar, la app deja añadir como cuenta de retirada una transferencia a IBAN, PayPal, Skrill o Neteller. Aún no hemos hecho ninguna retirada: cuando la hagamos añadiremos el plazo real, la atención al cliente y la nota.</p>")
        if p:
            prueba = (f"<h2>Nuestra prueba</h2><p>La hice el {fecha_larga(p['fecha'])} con una cuenta nueva.</p><ul>"
                      f"<li><b>Registro:</b> {p['registro_min']} minutos.</li><li><b>Verificación:</b> {e(p['verificacion'])}.</li>"
                      f"<li><b>Depósito:</b> {fnum(p['deposito']['importe'], 0)} € por {e(p['deposito']['metodo'])}, {e(p['deposito']['tiempo'])}.</li>"
                      f"<li><b>Retirada:</b> {fnum(p['retirada']['importe'], 0)} € por {e(p['retirada']['metodo'])}: pedida el {e(p['retirada']['pedida'])}, recibida el {e(p['retirada']['recibida'])}.</li>"
                      f"<li><b>Atención al cliente:</b> {e(p['soporte'])}.</li></ul>")
            if p.get("app"):
                prueba += "<h2>App</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in p["app"]) + "</ul>"
        pasos = "".join(f"<li>{x}</li>" for x in c["registro"])
        faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in c["faq"])
        fuentes = " · ".join(f'<a href="{u}" rel="nofollow noopener">{e(n)}</a>' for n, u in c["fuentes"])
        otras = " · ".join(f'<a href="/casas-de-apuestas/{o["slug"]}/">{e(o["nombre"])} opiniones</a>' for o in CASAS if o is not c)
        body = f"""<div class="wrap prose"><h1 style="margin-top:20px">{e(c['nombre'])} <span class="accent">opiniones</span></h1>
{byline()}
{aviso}
<div class="box"><p><b>Veredicto</b></p><ul>{ver}</ul></div>
{nota_html}
<table class="tbl"><tbody>{tabla}</tbody></table>
<p>{_boton(c, e)}</p>
{pend}
{''.join(f'<p>{T(x)}</p>' for x in c['intro'])}
<h2>Pros y contras</h2><p><b>A favor</b></p><ul>{pros}</ul><p><b>En contra</b></p><ul>{contras}</ul>
<p>Estos puntos salen de su web oficial y del registro de la DGOJ, consultados el {LICENCIAS_COMPROBADAS}. Con la prueba real añadiremos lo que solo se ve jugando.</p>
<h2>Cuotas</h2>{cuotas}
<h2>Mercados de fútbol y directo</h2>{''.join(f'<p>{x}</p>' for x in c['mercados'])}
{pagos}
{prueba}
<h2>Juego responsable en {e(c['nombre'])}</h2>{RG}<p>Las herramientas propias de la casa están en su página de <a href="{c['rg_url']}" rel="nofollow noopener">juego más seguro</a>.</p>
<h2>Quién está detrás y licencia</h2><p>{e(c['nombre'])} pertenece a <b>{e(c['titular'])}</b> ({e(c['sede'])}). Licencias DGOJ: {e(c['licencias'])}.</p>
<p>Puedes comprobarlo tú en el <a href="{BUSCADOR_DGOJ}">buscador oficial de operadores con licencia</a>: escribe el nombre de la empresa y saldrá con su dominio .es.</p>
<h2>Cómo registrarse en {e(c['nombre'])}, paso a paso</h2><p>Hace falta ser mayor de 18 años y residir en España. La casa comprueba tu identidad con los datos del DNI o NIE.</p><ol>{pasos}</ol>
<div class="faq"><h2>Preguntas frecuentes</h2>{faq}</div>
<p style="font-size:14px;color:var(--lav)">Fuentes: {fuentes} · <a href="{BUSCADOR_DGOJ}">Buscador de operadores de la DGOJ</a>.</p>
<p>Más fichas: {otras} · <a href="/casas-de-apuestas/">Comparativa de casas de apuestas</a> · <a href="/metodo/">Cómo elegimos los picks</a></p>
</div>"""
        schema = [{"@type": "Article", "@id": f"{SITE}/{url}#article", "headline": f"{c['nombre']} opiniones", "inLanguage": "es-ES",
                   "author": {"@id": AUTHOR["@id"]}, "publisher": {"@id": SITE + "/#org"}, "dateModified": hoy.isoformat(),
                   "about": {"@type": "Organization", "name": c["nombre"], "legalName": c["empresa"], "url": c["web"]}}]
        if nota:
            schema.append({"@type": "Review", "itemReviewed": {"@type": "Organization", "name": c["nombre"], "url": c["web"]},
                           "author": {"@id": AUTHOR["@id"]}, "reviewRating": {"@type": "Rating", "ratingValue": round(nota, 1), "bestRating": 10, "worstRating": 0}})
        if c["faq"]:
            schema.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]})
        desc = f"Opiniones de {c['nombre']}: licencia DGOJ, métodos de pago, cuotas y cómo registrarse. " + ("Con nuestra prueba real de depósito y retirada." if p else "Datos comprobados en la DGOJ y en su web oficial.")
        page(url + "index.html", f"{c['nombre']} opiniones: análisis de la casa de apuestas | Sportia", desc, body,
             crumbs=[("Casas de apuestas", "/casas-de-apuestas/"), (c["nombre"], "/" + url)], schema=schema)
        tarjetas.append((c, nota))

    # ---------- comparativa ----------
    filas = "".join(f"<tr><td><a href=\"/casas-de-apuestas/{c['slug']}/\"><b>{e(c['nombre'])}</b></a></td><td>{e(c['empresa'])}</td>"
                    f"<td>{c['deposito_min'] or 'En prueba'}</td><td>{'Sí' if c['metodos'] and 'Bizum' in c['metodos'] else ('En prueba' if not c['metodos'] else 'No')}</td>"
                    f"<td>{(fnum(n, 1) + '/10') if n else 'Tras la prueba'}</td></tr>" for c, n in tarjetas)
    ops = "".join(f"<tr><td>{e(n)}</td><td>{e(d)}</td></tr>" for n, d in OPERADORES_DGOJ)
    margen = ""
    if res:
        margen = ("<h2>Qué casa paga más: el margen, con datos</h2>"
                  "<p>La forma más limpia de comparar cuotas es el margen: lo que la casa se reserva en cada partido. Lo medimos con las cuotas de cierre de todos los partidos de LaLiga y la Premier de esta temporada, "
                  "con datos públicos de football-data.co.uk que se actualizan cada día:</p>" + tabla_margenes(res, fnum) +
                  "<p>La fila de la mejor cuota del mercado enseña lo que se gana comparando: quien coge siempre la cuota más alta reduce el margen a menos de la mitad. "
                  "De Winamax y Codere todavía no hay datos públicos equivalentes; los añadiremos con una muestra propia.</p>")
    faq = [("¿Cuántas casas de apuestas legales hay en España?", f"A {LICENCIAS_COMPROBADAS}, el buscador de la DGOJ muestra {len(OPERADORES_DGOJ) + 1} empresas con licencia de apuestas deportivas de contrapartida; {len(OPERADORES_DGOJ)} tienen web de juego activa."),
           ("¿Cómo sé si una casa de apuestas es legal?", "Su dominio termina en .es, muestra el sello de juego seguro y la empresa aparece en el buscador de operadores con licencia de ordenacionjuego.es."),
           ("¿Por qué Sportia usa Winamax para las cuotas?", "Porque una sola casa de referencia hace que el histórico se pueda comparar día a día. Si no tiene el mercado, usamos Codere o bwin, y si otra casa paga más en un pick, lo decimos."),
           ("¿Sportia cobra de las casas?", "Hoy no tenemos acuerdos con ninguna. Si en el futuro los hay, los enlaces irán marcados y cada página lo avisará. El pick nunca depende de la casa.")]
    faq_html = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faq)
    page("casas-de-apuestas/index.html", "Casas de apuestas legales en España: comparativa y opiniones | Sportia",
         "Comparativa de casas de apuestas con licencia DGOJ: Winamax, Codere y bwin. Métodos de pago, márgenes medidos con datos y la lista oficial de operadores legales.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">Casas de apuestas <span class="accent">legales en España</span></h1>
{byline()}
<p>En España solo pueden ofrecer apuestas las empresas con licencia de la <b>Dirección General de Ordenación del Juego (DGOJ)</b>. Aquí analizamos las tres casas que usamos para publicar nuestros picks, con datos que se pueden comprobar: licencia, pagos y cuánto se queda cada una en cada partido.</p>
<h2>Las casas que usamos</h2><p>Cada pick de Sportia se publica con la cuota de <b>Winamax</b>. Si Winamax no ofrece ese mercado, usamos <b>Codere</b> y, después, <b>bwin</b>. Por eso son las primeras fichas:</p>
<table class="tbl"><thead><tr><th>Casa</th><th>Empresa con licencia</th><th>Depósito mínimo</th><th>Bizum</th><th>Nota</th></tr></thead><tbody>{filas}</tbody></table>
<p>La nota llega después de probar cada casa con dinero real: registro, depósito, retirada y atención al cliente, con fecha y tiempos. Sin prueba hecha, no hay nota.</p>
{margen}
<h2>Cómo analizamos una casa</h2><p>Miramos lo que cambia el resultado a final de año y lo que te puede dar un disgusto:</p><ul>
<li><b>Licencia</b>: número y empresa titular, comprobados en la DGOJ.</li>
<li><b>Cuotas</b>: el margen medido con datos, no la impresión de un día.</li>
<li><b>Pagos</b>: métodos, mínimos y cuánto tarda de verdad una retirada.</li>
<li><b>Mercados de fútbol</b>: los que usamos en nuestros picks (goles, ambos marcan, hándicap, córners).</li>
<li><b>Juego responsable</b>: límites, autoexclusión y lo fácil que es usarlos.</li></ul>
<p>Los bonos no entran en la nota: cambian cada mes y su regulación está en revisión.</p>
<h2>Lista oficial de casas con licencia</h2><p>Estas son las empresas con licencia de apuestas deportivas de contrapartida en el <a href="{BUSCADOR_DGOJ}">buscador de la DGOJ</a>, consultado el {LICENCIAS_COMPROBADAS}. Que una casa esté aquí significa que es legal, no que la recomendemos.</p>
<details><summary style="cursor:pointer;color:var(--lime);font-weight:700">Ver las {len(OPERADORES_DGOJ)} casas con web de apuestas</summary>
<table class="tbl"><thead><tr><th>Empresa</th><th>Web principal</th></tr></thead><tbody>{ops}</tbody></table></details>
<div class="faq"><h2>Preguntas frecuentes</h2>{faq_html}</div>
<p>Sigue con <a href="/guias/que-es-una-cuota/">qué es una cuota y cómo se lee</a>, <a href="/guias/">nuestras guías</a> o el <a href="/historico/">histórico de picks</a>.</p></div>""",
         crumbs=[("Casas de apuestas", "/casas-de-apuestas/")],
         schema=[{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
                 {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/casas-de-apuestas/{c['slug']}/", "name": c["nombre"]} for i, (c, _) in enumerate(tarjetas)]}])
