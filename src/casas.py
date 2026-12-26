"""Casas de apuestas: comparativa (/casas-de-apuestas/) y una ficha por casa (/casas-de-apuestas/<slug>/).

Reglas (Guía de redacción, «Ficha de casa de apuestas»):
- Solo operadores con licencia DGOJ, comprobada en el buscador oficial (fecha en LICENCIAS_COMPROBADAS).
- Todo sale de la web oficial de cada casa, de nuestros datos o de la prueba real de Alejandro. Nada de bonos.
  No se inventan mediciones: lo que no hemos probado se cuenta con lo que publica la casa, y se dice así.
- La nota global es la media de las notas parciales (NOTAS). Los criterios están en CRITERIOS.
- Enlaces: si una casa tiene "afiliado", el botón lleva rel="sponsored nofollow" y la página muestra el aviso de comisión.
  Sin enlace de afiliado, el botón apunta a la web oficial con rel="nofollow".
"""
import datetime as dt, os

from hubs import NOMBRES, _fecha

LICENCIAS_COMPROBADAS = "21 de diciembre de 2026"
BUSCADOR_DGOJ = "https://www.ordenacionjuego.es/operadores-juego/operadores-licencia/operadores"
AVISO_COMISION = "Sportia puede recibir una comisión si te registras a través de algunos enlaces. No afecta a nuestros análisis."

CRITERIOS = [("Cuotas", "margen medio en 1X2, goles y ambos marcan frente a otras casas y al mercado de referencia"),
             ("Mercados", "variedad en fútbol, directo, cash out, crear apuesta y streaming"),
             ("Pagos", "métodos para depositar y para cobrar, mínimos y plazos publicados o medidos"),
             ("Atención", "canales, horario y, si la hemos usado, el tiempo real de respuesta")]

CASAS = [
    {
        "slug": "winamax", "nombre": "Winamax", "web": "https://www.winamax.es", "afiliado": None,
        "empresa": "Winamax, S.A.", "titular": "Winamax, S.A.",
        "sede": "domicilio social en París (Rue de Grenelle, 136 bis) y representación en España en el Paseo de la Castellana, 39, Madrid",
        "licencias": "licencias generales de Apuestas y Otros juegos, y singulares de Apuestas deportivas de contrapartida y Póquer. "
                     "Winamax enumera los tipos de licencia en el pie de su web, pero no los números de registro",
        "notas": {"Cuotas": 7.0, "Mercados": 8.0, "Pagos": 7.5, "Atención": 5.0},
        "datos": [("Licencia DGOJ", "Sí · Winamax, S.A. (apuestas deportivas de contrapartida)"),
                  ("Depósito", "Tarjeta, Bizum, PayPal, Apple Pay, Google Pay, transferencia, Skrill, Neteller y Paysafecard"),
                  ("Retirada", "Transferencia a IBAN, PayPal, Skrill o Neteller"),
                  ("Tiempos medidos", "Depósito acreditado 5 minutos después de abrir la cuenta; documentos validados en unos 70 minutos"),
                  ("Atención al cliente", "Email y formulario. Nuestra consulta tardó 2 días en responderse"),
                  ("App", "iPhone, iPad y Android · 4,6 sobre 5 en la App Store con 21.000 valoraciones"),
                  ("Empresa", "Winamax, S.A. (Francia)")],
        "veredicto": ["Es nuestra casa de referencia: cada pick de Sportia se publica con su cuota, porque cubre los mercados que usamos y tiene una app muy bien valorada.",
                      "No es la que mejor paga siempre: en 1X2 bwin suele dar algo más, y lo medimos cada día en esta página con datos que se actualizan solos.",
                      "El punto débil es la atención: su ayuda remite al email o al formulario, y nuestra consulta tardó 2 días en tener respuesta."],
        "pros": ["La app tiene un 4,6 sobre 5 en la App Store con 21.000 valoraciones.",
                 "Nueve formas de depositar, con Bizum, Apple Pay y Google Pay. Nuestro primer depósito se confirmó 5 minutos después de abrir la cuenta.",
                 "Valida el DNI rápido: a nosotros en unos 70 minutos, y su compromiso es un máximo de 72 horas.",
                 "Puedes anular una apuesta en los 2 minutos siguientes a hacerla, hasta 5 veces cada 24 horas.",
                 "Apuestas sistema, Supercuotas y cash out, con algunas exclusiones."],
        "contras": ["Su ayuda solo ofrece email o formulario, y tardaron 2 días en contestarnos.",
                    "En 1X2 su margen suele quedar por encima del de bwin; lo ves actualizado en la tabla de cuotas.",
                    "No hay cash out en mercados de jugador (goleador, asistencias, tiros, pases) ni en apuestas con devolución si hay empate.",
                    "No publica plazos de retirada fuera de la cuenta, y hasta enviar el DNI no puedes retirar ni depositar más de 150 € en total."],
        "secciones": [
            ("Qué es Winamax y por qué es nuestra casa de referencia",
             "<p>Winamax nació en Francia como sala de póker y hoy reparte su web española entre apuestas deportivas, póker y casino, con una sola cuenta y un solo saldo. "
             "La empresa titular es Winamax, S.A., con sede en París y representación en Madrid, y figura en el buscador de la DGOJ con el dominio winamax.es.</p>"
             "<p>En Sportia la usamos como casa de referencia: la cuota que ves en cada pick de Telegram y del <a href=\"/historico/\">histórico</a> es la de Winamax en el momento de publicar. "
             "{picks_txt} Usar siempre la misma casa hace que el histórico se pueda reproducir: cualquiera que hubiera seguido los picks en Winamax habría obtenido las mismas cuotas. "
             "Winamax cubre todas las competiciones y mercados que analizamos, así que no necesitamos una segunda casa.</p>"
             "<p>Que sea nuestra referencia no quiere decir que siempre pague más. En la comparativa de esta página, bwin dio mejor precio en la mayoría de resultados, y lo contamos igual.</p>"),
            ("Cuotas de Winamax, actualizadas cada día", "{CUOTAS_WMX}{CUOTAS_JORNADA}"
             "<p>Winamax presume en su web de un estudio de Odoxa de 2023 que la sitúa como la mejor cuota en el 37 % de los partidos analizados. Nuestras tablas no la ponen tan arriba en 1X2, donde bwin suele pagar algo más, "
             "pero sí muestran un margen estable, sin los bandazos de las casas que afinan mucho el partido estrella y cobran más en el resto.</p>"
             "<p>Para el tipo de pick que publicamos (más/menos goles, ambos marcan, hándicap, entre 1,50 y 2,20) la diferencia de cuota entre las tres casas suele ser de 2 a 5 céntimos. "
             "En una apuesta suelta no se nota; en cien, sí. Si tienes cuenta en varias, compara antes de apostar.</p>"),
            ("Mercados de fútbol, directo, cash out y streaming",
             "<p>La sección de fútbol cubre decenas de países, con LaLiga, Segunda, Copa del Rey y Supercopa en España, las cinco grandes ligas europeas con sus segundas divisiones y competiciones como la Saudi Pro League, la Liga MX o la Copa Libertadores. "
             "Hay pre-partido, directo, calendario de próximos partidos, MultiFútbol (todos los partidos de una jornada a la vez) y Supercuotas.</p>"
             "<p>Tres funciones que conviene conocer:</p><ul>"
             "<li><b>Cash out</b>: está en la mayoría de apuestas, pero desaparece si una cuota se suspende, en combinadas exige que todas las selecciones sigan activas y no existe en mercados de jugador ni en apuestas con devolución si hay empate. En directo falla más, porque las cuotas se mueven.</li>"
             "<li><b>Anular apuesta</b>: tienes 2 minutos desde que la validas para deshacerla, desde el historial de apuestas en curso, hasta 5 veces cada 24 horas. Es útil para corregir un importe mal tecleado.</li>"
             "<li><b>Apuesta sistema</b>: agrupa varias combinadas en una sola jugada para cobrar aunque falle alguna selección.</li></ul>"
             "<p>Si una selección de una combinada se anula, cuenta como ganadora a cuota 1,00 y se recalcula la cuota total. La app se anuncia en la App Store con retransmisiones en directo («live stream»).</p>"),
            ("Depósitos y retiradas",
             "<p>Para depositar, Winamax acepta tarjeta bancaria, Bizum, PayPal, Apple Pay, Google Pay, transferencia (a través de TrueLayer), Skrill, Neteller y Paysafecard. "
             "Para cobrar, la app deja añadir como cuenta de retirada una transferencia a tu IBAN, PayPal, Skrill o Neteller. Bizum, Apple Pay, Google Pay y Paysafecard sirven solo para meter dinero.</p>"
             "<p>Dos reglas que conviene saber antes del primer ingreso:</p><ul>"
             "<li>Hasta que envías la copia del DNI o NIE no puedes retirar ni depositar más de 150 € en total. Mándala nada más registrarte.</li>"
             "<li>Cada tarjeta solo puede estar en una cuenta de Winamax. Si ya la usaste en otra, hay que pedir al soporte que la desbloquee.</li></ul>"
             "<p>Winamax no publica plazos de retirada fuera del área de cliente. Confirma por email cada retirada procesada y la muestra en el historial de transacciones.</p>"),
            ("Nuestra prueba",
             "<p>Abrimos la cuenta el 13 de enero de 2026 y estos son los tiempos según los correos de la propia casa:</p><ul>"
             "<li><b>20:29</b> · correo de bienvenida y confirmación de la cuenta.</li>"
             "<li><b>20:34</b> · depósito confirmado, 5 minutos después.</li>"
             "<li><b>21:39</b> · documentos validados, unos 70 minutos después del registro. Su compromiso oficial es de 72 horas como máximo.</li></ul>"
             "<p>El 17 de junio de 2026 a las 19:26 escribimos al soporte porque nos rechazaron una apuesta en directo. La respuesta llegó el 19 de junio a las 18:49, casi dos días después. "
             "La causa era su «Normativa Live» (punto 3.4 del reglamento): para apostar en un partido ya empezado hay que tener saldo en la cuenta antes del inicio del evento. "
             "Si sueles apostar en directo, deposita antes del pitido inicial.</p>"
             "<p>Todavía no hemos retirado dinero de esta cuenta, así que no damos un plazo de retirada medido por nosotros.</p>"),
            ("App",
             "<p>Winamax tiene app para iPhone, iPad y Android, además de la web. En la App Store tiene un 4,6 sobre 5 con 21.000 valoraciones y figuraba entre las cinco primeras de la categoría Deportes cuando la revisamos, en diciembre de 2026. "
             "Desde la misma app se apuesta, se juega al póker y se gestiona la cuenta: depósitos, cuentas de retirada, límites e historial.</p>"),
            ("Atención al cliente",
             "<p>Su FAQ remite al formulario de tu perfil y al email (soporte@winamax.es); no indica teléfono ni chat. Nuestra consulta tardó casi dos días en responderse, "
             "y la respuesta fue correcta y con la regla exacta del reglamento. Para una duda urgente, como una apuesta en directo rechazada, es lento.</p>"),
        ],
        "rg_extra": "En Winamax los límites de depósito se cambian en «Mi cuenta», «Límites de juego». Bajarlos es inmediato; para subirlos tienen que pasar 3 meses desde la última subida.",
        "registro": ["Entra en winamax.es o en la app y pulsa «Registrarse».",
                     "Rellena tus datos con el mismo nombre y DNI o NIE que tu cuenta bancaria.",
                     "Activa la cuenta desde el correo de bienvenida. Si no llega, mira en la carpeta de spam.",
                     "Envía una copia del DNI o NIE desde tu perfil o a soporte@winamax.es en ese mismo momento. A nosotros nos lo validaron en unos 70 minutos.",
                     "Fija tus límites de depósito en «Límites de juego» antes del primer ingreso.",
                     "Haz el primer depósito. Si piensas apostar en directo, hazlo antes de que empiece el partido."],
        "faq": [("¿Winamax es legal en España?", "Sí. Winamax, S.A. figura en el buscador de operadores con licencia de la DGOJ con el dominio winamax.es y tiene licencia de apuestas deportivas de contrapartida."),
                ("¿Cuánto tarda Winamax en verificar la cuenta?", "Su compromiso es de 72 horas como máximo. A nosotros nos validaron los documentos en unos 70 minutos."),
                ("¿Por qué Winamax me rechaza una apuesta en directo?", "Por su Normativa Live (punto 3.4 del reglamento): para apostar en directo hay que tener saldo en la cuenta antes de que empiece el evento."),
                ("¿Se puede retirar con Bizum en Winamax?", "No. Bizum sirve para depositar; para cobrar están la transferencia a IBAN, PayPal, Skrill y Neteller."),
                ("¿Por qué Sportia usa las cuotas de Winamax?", "Porque una sola casa de referencia hace que el histórico se pueda comparar día a día. Si otra casa paga más, lo decimos, como en la comparativa de esta página.")],
        "fuentes": [("Pie legal de winamax.es", "https://www.winamax.es/apuestas-deportivas"), ("FAQ de Winamax", "https://www.winamax.es/poker/faq.php"),
                    ("Juego más seguro en Winamax", "https://www.winamax.es/respecto-a-winamax_proteccion-de-los-jugadores_juego-responsable")],
        "rg_url": "https://www.winamax.es/respecto-a-winamax_proteccion-de-los-jugadores_juego-responsable",
    },
    {
        "slug": "codere", "nombre": "Codere", "web": "https://www.codere.es", "afiliado": None,
        "empresa": "Codere Online, S.A.U.", "titular": "Codere Online, S.A.U.",
        "sede": "Calle Pedro Navarro 9, 52006 Melilla",
        "licencias": "225-11/GA/A86346038/SGR (Apuestas), 223-11/GO/A86346038/SGR (Otros juegos), ADC/2014/001 (Apuestas deportivas de contrapartida), "
                     "AOC/2014/002, AHC/2014/002, MAZ/2015/032, RLT/2016/009 y BLJ/2016/007",
        "notas": {"Cuotas": 6.5, "Mercados": 8.5, "Pagos": 8.5, "Atención": 9.0},
        "datos": [("Licencia DGOJ", "Sí · Codere Online, S.A.U. (ADC/2014/001)"),
                  ("Depósito mínimo", "10 € (1 € con transferencia rápida; sin mínimo por transferencia bancaria)"),
                  ("Depósito", "Visa, Mastercard, Bizum, PayPal, Skrill, Neteller, Paysafecard, MuchBetter, Rapid Transfer, transferencia rápida y transferencia bancaria"),
                  ("Retirada", "Transferencia rápida (menos de 2 min con la mayoría de bancos), PayPal (máx. 8 h), MuchBetter (al instante), transferencia (2-3 días laborables)"),
                  ("Atención al cliente", "Teléfono gratuito 24 h (91 343 29 50), chat 24 h y email"),
                  ("App", "App para móvil, además de la web"),
                  ("Empresa", "Codere Online, S.A.U. (Melilla)")],
        "veredicto": ["Es la mejor de las tres en atención, con teléfono gratuito y chat las 24 horas, y en pagos: once métodos de depósito y retiradas por transferencia rápida en minutos.",
                      "Sus cuotas son las más irregulares de las tres: afina mucho el partido estrella de cada jornada y deja más margen en el resto.",
                      "Si tienes cuenta en ella, sirve para comparar: en el partido grande de cada jornada a veces paga más que Winamax."],
        "pros": ["Teléfono gratuito y chat las 24 horas, los 7 días de la semana.",
                 "Once formas de depositar, sin comisión por su parte, y transferencia rápida desde 1 €.",
                 "Retiradas por transferencia rápida en menos de 2 minutos con la mayoría de bancos, y por PayPal en 8 horas como máximo.",
                 "Más de 150 mercados por partido de LaLiga, con córners, tarjetas, goleadores y «Crea tu apuesta mejorada».",
                 "Publica sus ocho números de licencia y la empresa titular en el pie de la web."],
        "contras": ["Fuera del partido estrella de la jornada, su margen en 1X2 suele ser el más alto de las tres casas que analizamos.",
                    "Bizum y Paysafecard sirven para depositar, pero no para cobrar.",
                    "Si tu primer depósito es con PayPal, solo podrás cobrar por PayPal y en esa misma cuenta.",
                    "La primera retirada por transferencia bancaria exige un recibo donde salgan tu nombre y tu número de cuenta."],
        "secciones": [
            ("Qué es Codere",
             "<p>Codere es un grupo de juego con origen en España y salas y locales de apuestas físicos, que lleva desde 2008 en el juego online español. La web la explota Codere Online, S.A.U., con sede en Melilla, "
             "y aparece en el buscador de la DGOJ con tres dominios: codere.es, codereapuestas.es y m.apuestas.codere.es.</p>"
             "<p>No la usamos para publicar los picks, que van siempre con la cuota de Winamax, pero la analizamos porque lleva en el mercado español desde 2008. Es la única de las tres con red de locales propios, algo que se nota en extras como la Tarjeta Codere.</p>"),
            ("Cuotas de Codere frente a otras casas",
             "<p>Codere no aparece en ninguna fuente pública de cuotas que podamos descargar cada día gratis, así que la comparamos a mano, poniendo sus cuotas 1X2 de LaLiga al lado de las de Winamax y bwin a la misma hora. "
             "En esas comparaciones, en el partido estrella de la jornada, el que más se apuesta, Codere bajó mucho el margen y dio la mejor cuota de las tres; en el resto su margen fue más alto que el de Winamax y bwin y rara vez fue la que más pagaba.</p>"
             "<p>La lectura práctica: si apuestas en Codere, compara la cuota con otra casa, sobre todo fuera del partido grande. Como referencia, esta es la jornada con las cuotas de bwin, Bet365 y Winamax, que se actualiza sola:</p>{CUOTAS_JORNADA}"
             "<p>Vigila también su sección «Crea tu apuesta mejorada», donde publica cuotas subidas en combinaciones del mismo partido.</p>"),
            ("Mercados de fútbol, directo y extras",
             "<p>Cada partido de LaLiga tiene alrededor de 155 mercados: 1X2, doble oportunidad, 1X2 con ventaja de 2 goles, ambos marcan, marca gol y primer goleador, 1X2 y goles, goles de cada equipo, córners, tarjetas y mercados de la primera parte. "
             "En directo había más de 90 eventos abiertos cuando lo revisamos, con 1X2 y más/menos en la misma pantalla.</p>"
             "<p>Además de fútbol cubre baloncesto, tenis, automovilismo, boxeo y MMA, béisbol, fútbol americano, esports y carreras de caballos y galgos. Tiene juegos propios para fútbol, como Codere Fantasy y Codere Survivor, y un simulador de apuestas.</p>"),
            ("Depósitos y retiradas",
             "<p>Ningún método de depósito tiene comisión. Estos son los mínimos y plazos que publica Codere:</p>{PAGOS}"
             "<p>La diferencia importante está en cobrar. Bizum y Paysafecard solo sirven para meter dinero, y PayPal solo sirve para sacar si antes metiste por PayPal. "
             "La transferencia rápida es la opción más útil: deposita desde 1 €, cobra desde 20 € y, según Codere, llega en menos de 2 minutos con la mayoría de bancos (Revolut y BBVA aún más rápido; Caixa e ING pueden tardar unas horas).</p>"
             "<p>Los cargos con tarjeta aparecen en el banco como «Codere Apuestas, S.A.U.». Solo se aceptan tarjetas y monederos a tu nombre.</p>"),
            ("Registro y verificación",
             "<p>El acceso exige registro y verificación de identidad, como en cualquier casa con licencia. La primera vez que cobras por transferencia bancaria, Codere pide además un recibo (luz, internet, móvil) con tu nombre y el número de cuenta, y su departamento de seguridad revisa la solicitud antes de pagarla.</p>"),
            ("App",
             "<p>Codere tiene app para móvil y una web adaptada (m.apuestas.codere.es) con las mismas secciones: deportes, directo, casino, promociones y cuenta. Desde la app se gestiona la cuenta, se consultan los mercados y se revisa el historial de actividad.</p>"),
            ("Atención al cliente",
             "<p>Es la mejor de las tres en canales: teléfono gratuito 24 horas, los 7 días de la semana (91 343 29 50), chat en tiempo real también 24 horas y email (apuestas@codere.com). Para una duda con una apuesta en directo, poder llamar marca la diferencia.</p>"),
        ],
        "rg_extra": "Codere ofrece límites de depósito y autoexclusión en su sección de juego responsable, y enlaza al RGIAJ y a JugarBien.es.",
        "pagos": [("Visa / Mastercard", "10 €", "No disponible"), ("Bizum", "10 €", "No disponible"), ("Transferencia rápida", "1 €", "20 € · menos de 2 min con la mayoría de bancos"),
                  ("PayPal", "10 €", "20 € · máximo 8 h (solo si depositaste con PayPal)"), ("Transferencia bancaria", "Sin mínimo · 1-3 días", "1 € · 2-3 días laborables"),
                  ("MuchBetter", "10 €", "20 € · al instante"), ("Paysafecard", "10 €", "No disponible"), ("Neteller", "10 €", "No disponible"),
                  ("Rapid Transfer", "10 €", "No disponible")],
        "registro": ["Entra en codere.es y pulsa «Regístrate».",
                     "Rellena tus datos con el mismo nombre y DNI o NIE que tu cuenta bancaria: Codere solo acepta tarjetas y monederos a tu nombre.",
                     "Verifica tu identidad para poder jugar con dinero real.",
                     "Fija tus límites de depósito en la sección de juego responsable.",
                     "Elige el primer depósito pensando en cómo quieres cobrar: si entras con PayPal, cobrarás por PayPal. La transferencia rápida sirve para las dos cosas."],
        "faq": [("¿Codere es legal en España?", "Sí. Codere Online, S.A.U. figura en el buscador de la DGOJ con codere.es, codereapuestas.es y m.apuestas.codere.es, y tiene licencia de apuestas deportivas de contrapartida (ADC/2014/001)."),
                ("¿Se puede retirar con Bizum en Codere?", "No. En su página de cobros los métodos son transferencia rápida, PayPal, transferencia bancaria y MuchBetter. Bizum solo sirve para depositar."),
                ("¿Cuál es el depósito mínimo en Codere?", "10 € con la mayoría de métodos, 1 € con transferencia rápida y sin mínimo con transferencia bancaria."),
                ("¿Codere tiene teléfono de atención al cliente?", "Sí, el 91 343 29 50, gratuito y disponible las 24 horas, los 7 días de la semana. También tiene chat 24 horas y email."),
                ("¿Cuánto tarda Codere en pagar?", "Según la casa: menos de 2 minutos con transferencia rápida en la mayoría de bancos, un máximo de 8 horas con PayPal y 2-3 días laborables con transferencia bancaria.")],
        "fuentes": [("Depósitos en Codere", "https://www.codere.es/ayuda/deposito-online"), ("Cobros en Codere", "https://www.codere.es/ayuda/cobro-online"),
                    ("Pie legal de codere.es", "https://www.codere.es")],
        "rg_url": "https://www.codere.es/ayuda/juego-responsable",
    },
    {
        "slug": "bwin", "nombre": "bwin", "web": "https://www.bwin.es", "afiliado": None,
        "empresa": "ElectraWorks (Ceuta), S.A.", "titular": "ElectraWorks (Ceuta), S.A. (antes ElectraWorks (Malta) Plc), del grupo Entain",
        "sede": "Ceuta",
        "licencias": "6-11/GA/N0461246A/SGR (Apuestas), 5-11/GO/N0461246A/SGR (Otros juegos), 10-11/ADC/N0461246A/SGR (Apuestas deportivas de contrapartida), "
                     "AOC/2021/026, MAZ/2014/014, 8-11/RLT/N0461246A/SGR, 9-11/BLJ/N0461246A/SGR y 11-11/POQ/N0461246A/SGR",
        "notas": {"Cuotas": 8.5, "Mercados": 9.0, "Pagos": 7.5, "Atención": 7.0},
        "margen": "BW",
        "datos": [("Licencia DGOJ", "Sí · ElectraWorks (Ceuta), S.A. (10-11/ADC/N0461246A/SGR)"),
                  ("Depósito", "Visa, Mastercard, Maestro, Bizum, PayPal, Apple Pay, Google Pay, Paysafecard, Aircash Pay y transferencia bancaria"),
                  ("Retirada", "Visa con pagos rápidos (unas 4 h), PayPal y transferencia (revisión de hasta 2 días laborables y 1-4 días más)"),
                  ("Atención al cliente", "Centro de ayuda y teléfono +34 856 14 45 55, de 9:00 a 22:00 todos los días"),
                  ("Funciones", "Cobro inmediato, Cobro automático, Editar apuesta, Crea tu Apuesta+ y vídeo en directo"),
                  ("Empresa", "ElectraWorks (Ceuta), S.A., del grupo Entain")],
        "veredicto": ["Es la que mejor paga de las tres en 1X2: en nuestras comparaciones suele tener el margen más bajo, sobre todo en empates y en favoritos claros.",
                      "Es la más completa en herramientas de apuesta: cobro inmediato y automático, editar apuesta, Crea tu Apuesta+ y vídeo en directo.",
                      "Pierde puntos en pagos: una retirada por transferencia puede tardar hasta 2 días de revisión más 1-4 días de banco."],
        "pros": ["El margen más bajo de las tres en 1X2, medido cada día con datos públicos.",
                 "Editar apuesta: añade o quita selecciones de una apuesta abierta, también en directo.",
                 "Cobro inmediato con versión automática: fijas un importe y la apuesta se cierra sola si lo alcanza.",
                 "Vídeo en directo gratis con saldo positivo o actividad en las últimas 24 horas.",
                 "Bizum integrado en el cajero: escribes el móvil y confirmas en la app del banco."],
        "contras": ["{contra_margen}",
                    "Las retiradas pasan por una revisión interna de hasta 2 días laborables; por transferencia se suman 1-4 días de banco.",
                    "Si PayPal es tu método de mayor importe en los últimos 3 meses, tienes que retirar por PayPal lo depositado con él antes de usar otro método.",
                    "El teléfono solo atiende de 9:00 a 22:00."],
        "secciones": [
            ("Qué es bwin",
             "<p>bwin es una de las marcas con más años en el mercado español regulado: sus licencias son de la primera hornada de 2011. La explota ElectraWorks (Ceuta), S.A., del grupo británico Entain, "
             "que también tiene partycasino.es y partypoker.es con las mismas licencias. En el buscador de la DGOJ aparece como ElectraWorks Ceuta, S.A. con los tres dominios.</p>"
             "<p>No la usamos para publicar los picks, que van siempre con la cuota de Winamax, pero es la casa con la que más la comparamos. Y es la única de las tres cuyas cuotas se pueden medir cada día con datos públicos, porque football-data.co.uk recoge sus cuotas de cierre.</p>"),
            ("Cuotas de bwin, actualizadas cada día",
             "<p>bwin es la única de las tres cuyas cuotas recoge una fuente pública, football-data.co.uk, así que podemos medirla partido a partido sin copiar nada a mano. Primero, la jornada en curso:</p>{CUOTAS_JORNADA}"
             "<p>Cuando la comparamos con Winamax y Codere a la misma hora, bwin suele dar la mejor cuota en la mayoría de resultados, sobre todo en empates y en favoritos claros. Frente a Bet365, en cambio, suele quedar un poco por detrás.</p>"
             "{MARGEN_TEMPORADA}"),
            ("Mercados de fútbol, directo, cash out y streaming",
             "<p>Cada página de liga muestra 1X2 y más/menos goles en la misma vista, con cuotas especiales, apuestas a largo plazo (campeón de LaLiga) y clasificaciones. "
             "Las herramientas son lo mejor de bwin:</p><ul>"
             "<li><b>Crea tu Apuesta+</b>: combina dos o más pronósticos del mismo partido. Si una selección se anula, se anula toda la apuesta.</li>"
             "<li><b>Cobro inmediato</b>: cash out en simples y combinadas, antes del partido y en directo. No existe en apuestas sistema.</li>"
             "<li><b>Cobro automático y Notificar</b>: fijas un importe y bwin cierra la apuesta o te avisa cuando el cobro llega a él.</li>"
             "<li><b>Editar apuesta</b>: cambia selecciones de una apuesta abierta, antes y durante el partido. Técnicamente hace un cobro inmediato y una apuesta nueva.</li>"
             "<li><b>Vídeo en directo</b>: gratis para usuarios con saldo positivo (sin contar bonos) o con actividad en las últimas 24 horas. Los partidos disponibles dependen de tu ubicación.</li></ul>"
             "<p>También tiene SuperCuotas y apuestas con un clic.</p>"),
            ("Depósitos y retiradas",
             "<p>bwin acepta diez métodos de depósito: Visa, Mastercard, Maestro, Bizum, PayPal, Apple Pay, Google Pay, Paysafecard, Aircash Pay y transferencia bancaria. "
             "El depósito con Bizum se hace sin salir del cajero: escribes el móvil, confirmas en la app del banco con huella, cara o PIN, y el dinero entra al instante. Tienes de 4 a 7 minutos para confirmar; si no, se cancela sin cargo.</p>"
             "<p>Para cobrar, estos son los plazos que publica:</p><ul>"
             "<li><b>Visa</b> con pagos rápidos: un par de horas de revisión y unas 4 horas hasta tu cuenta.</li>"
             "<li><b>Transferencia bancaria</b>: revisión interna de hasta 2 días laborables y 1-4 días laborables más hasta el banco. Solo a cuentas del mismo país que tu cuenta de usuario.</li>"
             "<li><b>PayPal</b>: puedes cobrar en la cuenta PayPal con la que depositaste. Si PayPal es tu método de mayor importe en los últimos 3 meses, primero tienes que retirar por PayPal lo que metiste con él.</li></ul>"),
            ("Registro y verificación",
             "<p>Hace falta ser mayor de 18 años y verificar la identidad. Mientras la cuenta no está verificada, o si tienes una retirada sin procesar o has subido los límites de depósito en los últimos 30 días, bwin no te deja acceder a promociones, como marca el Real Decreto 958/2020.</p>"),
            ("App y web móvil",
             "<p>La web de bwin está adaptada al móvil, con su propio índice de ayuda para la versión móvil: talón de apuestas, «Mis apuestas», cobro inmediato y apuestas con un clic.</p>"),
            ("Atención al cliente",
             "<p>bwin tiene un centro de ayuda muy completo, con las reglas de cada deporte y de cada función, y un teléfono de atención, el +34 856 14 45 55, de 9:00 a 22:00 todos los días. Fuera de ese horario hay que usar el centro de contacto.</p>"),
        ],
        "rg_extra": "En bwin las herramientas están en «Juego más seguro», dentro de la ayuda.",
        "registro": ["Entra en bwin.es y pulsa el botón de registro.",
                     "Rellena tus datos con el mismo nombre y DNI o NIE que tu cuenta bancaria.",
                     "Verifica tu cuenta con el documento de identidad cuando te lo pidan.",
                     "Fija tus límites de depósito en «Juego más seguro».",
                     "Si depositas con Bizum, ten abierta la app del banco: la confirmación llega como notificación y caduca en 4-7 minutos."],
        "faq": [("¿bwin es legal en España?", "Sí. ElectraWorks Ceuta, S.A. figura en el buscador de la DGOJ con bwin.es, partycasino.es y partypoker.es, con licencia de apuestas deportivas de contrapartida 10-11/ADC/N0461246A/SGR."),
                ("¿Cuánto tarda bwin en pagar?", "Con Visa, unas 4 horas tras un par de horas de revisión. Por transferencia, hasta 2 días laborables de revisión y 1-4 días más de banco."),
                ("¿Cómo se deposita con Bizum en bwin?", "Eliges Bizum en el cajero, escribes el móvil vinculado y el importe, y confirmas en la app del banco con huella, cara o PIN. Si tu banco usa clave Bizum, te lleva a una página externa."),
                ("¿Se pueden ver partidos en bwin?", "Sí, con el vídeo en directo: es gratis si tienes saldo positivo (sin bonos) o has tenido actividad en las últimas 24 horas."),
                ("¿Las cuotas de bwin son buenas?", "De las tres que analizamos, suele ser la que mejor paga en 1X2. Con todos los partidos de la temporada, su margen queda algo por encima del de Bet365 y por debajo de la media del mercado.")],
        "fuentes": [("Pie legal de bwin.es", "https://www.bwin.es/es/sports"), ("Ayuda de bwin", "https://help.bwin.es/es/general-information"),
                    ("Bizum en bwin", "https://help.bwin.es/es/general-information/payments/payment-methods/bizum"),
                    ("Datos de cuotas: football-data.co.uk", "https://www.football-data.co.uk/")],
        "rg_url": "https://help.bwin.es/es/general-information/responsible-gaming",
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




# ---------------- cuotas que se actualizan solas ----------------
# data/cuotas/AAAA-MM-DD.json: copia del odds_<día>.json que genera cada mañana el sistema de picks (OddsPapi, plan gratis,
# sin consultas extra): por partido, cuotas de Winamax y de Pinnacle (mercado de referencia, sin licencia en España) en 1X2,
# más/menos goles y ambos marcan. Lo sube la tarea de las 12:27 (guarda solo los últimos 30 días). Si no hay archivos, las secciones que dependen de él no salen.
import glob, json, unicodedata, difflib


def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    for w in (" fc", "fc ", " cf", "cf ", "club ", " club", "cd ", "rcd ", "ud ", "sd ", "ca "):
        s = s.replace(w, " ")
    return " ".join(s.split())


def cargar_cuotas(root, hoy, dias=30):
    out = []
    for fn in sorted(glob.glob(os.path.join(root, "data", "cuotas", "*.json"))):
        try:
            d = dt.date.fromisoformat(os.path.basename(fn)[:10])
        except ValueError:
            continue
        if 0 <= (hoy - d).days <= dias:
            try:
                out.append((d, json.load(open(fn, encoding="utf-8"))))
            except (ValueError, OSError):
                pass
    return out


def _m(mk, book):
    v = [x.get(book) for x in (mk or {}).values()]
    return (sum(1 / x for x in v) - 1) if v and all(v) else None


def resumen_winamax(dias_cuotas):
    """Margen medio de Winamax y de Pinnacle por mercado en los partidos con las dos cuotas."""
    acc = {}
    for _, items in dias_cuotas:
        for it in items:
            for mk in ("1X2", "Goles 2.5", "Ambos marcan"):
                w, p = _m(it.get("mercados", {}).get(mk), "winamax"), _m(it.get("mercados", {}).get(mk), "pinnacle")
                if w is not None and p is not None:
                    a = acc.setdefault(mk, [0, 0.0, 0.0])
                    a[0] += 1; a[1] += w; a[2] += p
    return {k: (n, w / n, p / n) for k, (n, w, p) in acc.items() if n}


def bloque_winamax(dias_cuotas, fnum, limite=8):
    if not dias_cuotas:
        return ""
    r = resumen_winamax(dias_cuotas)
    html = ""
    if r:
        dias = len(dias_cuotas)
        filas = "".join(f"<tr><td>{k}</td><td>{n}</td><td>{fnum(w * 100, 1)} %</td><td>{fnum(p * 100, 1)} %</td></tr>" for k, (n, w, p) in r.items())
        html += (f"<p>Cada mañana nuestro sistema descarga las cuotas de Winamax y las de Pinnacle, la casa internacional de margen más bajo que usamos como referencia del precio justo (no tiene licencia en España). "
                 f"Este es el margen medio de Winamax en los mercados que más usamos, con los partidos que analizó el sistema " + ("hoy" if dias == 1 else f"en los últimos {dias} días") + ":</p>"
                 f'<table class="tbl"><thead><tr><th>Mercado</th><th>Partidos</th><th>Margen Winamax</th><th>Margen Pinnacle</th></tr></thead><tbody>{filas}</tbody></table>')
    fecha, items = dias_cuotas[-1]
    filas = ""
    for it in items[:limite]:
        mk = it.get("mercados", {}).get("1X2") or {}
        w = [mk.get(k, {}).get("winamax") for k in ("1", "X", "2")]
        p = [mk.get(k, {}).get("pinnacle") for k in ("1", "X", "2")]
        if all(w) and all(p):
            filas += (f"<tr><td>{it['partido']}<br><span style=\"font-size:13px;color:var(--lav)\">{it.get('competicion', '')} · {it.get('hora', '')}</span></td>"
                      f"<td>{' · '.join(fnum(x) for x in w)}</td><td>{' · '.join(fnum(x) for x in p)}</td><td>{fnum(_m(mk, 'winamax') * 100, 1)} %</td></tr>")
    if filas:
        html += (f"<p>Las cuotas 1X2 de la última descarga ({fecha.strftime('%d/%m/%Y')}), con el margen de Winamax en cada partido:</p>"
                 f'<table class="tbl"><thead><tr><th>Partido</th><th>Winamax</th><th>Pinnacle</th><th>Margen Winamax</th></tr></thead><tbody>{filas}</tbody></table>')
    return html


def _buscar_wmx(dias_cuotas, f, h, a):
    """Cuotas 1X2 de Winamax para un partido de football-data (mismo día, nombres parecidos)."""
    best, score = None, 0
    for d, items in dias_cuotas:
        for it in items:
            partes = it.get("partido", "").split(" - ")
            if len(partes) != 2:
                continue
            s = (difflib.SequenceMatcher(None, _norm(h), _norm(partes[0])).ratio() + difflib.SequenceMatcher(None, _norm(a), _norm(partes[1])).ratio()) / 2
            if s > score and abs((d - f).days) <= 1:
                best, score = it, s
    if best and score >= 0.6:
        mk = best.get("mercados", {}).get("1X2") or {}
        w = [mk.get(k, {}).get("winamax") for k in ("1", "X", "2")]
        return w if all(w) else None
    return None


def jornada(root, hoy, dias_cuotas):
    """Partidos de la jornada en curso o la siguiente de LaLiga y Premier (fixtures.csv de football-data, que se actualiza dos veces por semana)."""
    import csv
    fn = os.path.join(root, "data", "ligas", "fixtures.csv")
    if not os.path.exists(fn):
        return []
    out = []
    for r in csv.DictReader(open(fn, encoding="utf-8-sig")):
        f = _fecha(r.get("Date", ""))
        o = {c: [_f(r.get(f"{c}{x}")) for x in "HDA"] for c in ("B365", "BW", "Max")}
        if not f or (f - hoy).days < -3 or not all(o["BW"]) or not all(o["B365"]):
            continue
        h, a = NOMBRES.get(r["HomeTeam"], r["HomeTeam"]), NOMBRES.get(r["AwayTeam"], r["AwayTeam"])
        o["WMX"] = _buscar_wmx(dias_cuotas, f, h, a)
        out.append({"f": f, "liga": "LaLiga" if r.get("Div") == "SP1" else "Premier League", "h": h, "a": a, "o": o})
    out.sort(key=lambda m: (m["f"], m["liga"], m["h"]))
    futuros = [m for m in out if m["f"] >= hoy]
    return futuros if len(futuros) >= 4 else out[-10:]


def bloque_jornada(jor, fnum, limite=10):
    if not jor:
        return ""
    con_wmx = any(m["o"]["WMX"] for m in jor)
    casas = [("BW", "bwin"), ("B365", "Bet365")] + ([("WMX", "Winamax")] if con_wmx else [])
    head = "".join(f"<th>{n}</th>" for _, n in casas)
    filas, mejor_bw, mg = "", 0, {c: [] for c, _ in casas}
    for m in jor[:limite]:
        celdas = ""
        for c, _ in casas:
            v = m["o"][c]
            if not v:
                celdas += "<td>—</td>"; continue
            mg[c].append(sum(1 / x for x in v) - 1)
            celdas += "<td>" + " · ".join((f"<b class=\"pos\">{fnum(x)}</b>" if x >= max(m["o"][k][i] for k, _ in casas if m["o"][k]) else fnum(x)) for i, x in enumerate(v)) + "</td>"
        filas += f"<tr><td>{m['f'].strftime('%d/%m')} · {m['h']} - {m['a']}<br><span style=\"font-size:13px;color:var(--lav)\">{m['liga']}</span></td>{celdas}</tr>"
    medias = "".join(f"<td><b>{fnum(sum(v) / len(v) * 100, 1)} %</b></td>" if v else "<td>—</td>" for v in mg.values())
    filas += f"<tr><td><b>Margen medio</b></td>{medias}</tr>"
    return ("<p>Cuotas 1X2 de los partidos de la jornada de LaLiga y la Premier (local · empate · visitante). En verde, la mejor de cada resultado. "
            "Las de bwin y Bet365 las publica football-data.co.uk dos veces por semana" + (" y las de Winamax salen de la descarga diaria de nuestro sistema, así que pueden ser de horas distintas" if con_wmx else "") + ". La tabla se actualiza sola cada día.</p>"
            f'<table class="tbl"><thead><tr><th>Partido</th>{head}</tr></thead><tbody>{filas}</tbody></table>')


# ---------------- páginas ----------------
def _boton(c, e):
    if c.get("afiliado"):
        return f'<a class="btn" href="{e(c["afiliado"])}" target="_blank" rel="sponsored nofollow noopener">Ir a {e(c["nombre"])}</a>'
    return f'<a class="btn" href="{e(c["web"])}" target="_blank" rel="nofollow noopener">Web oficial de {e(c["nombre"])}</a>'


def nota(c):
    v = list(c["notas"].values())
    return sum(v) / len(v)


def sitemap_urls():
    return [f"casas-de-apuestas/{c['slug']}/" for c in CASAS]


RG = ("<p>Todas las casas con licencia en España están obligadas a ofrecer las mismas herramientas básicas, y conviene usarlas desde el primer día:</p><ul>"
      "<li><b>Límites de depósito</b> diarios, semanales y mensuales. Bajarlos es inmediato; subirlos tiene plazos y controles.</li>"
      "<li><b>Autoexclusión</b> temporal en la propia casa.</li>"
      "<li><b>Registro de actividad</b>: lo que has depositado, apostado y retirado.</li>"
      "<li><b>RGIAJ</b>: la inscripción en el <a href=\"https://www.ordenacionjuego.es/participantes-juego/juego-responsable/rgiaj\">Registro General de Interdicciones de Acceso al Juego</a> te bloquea en todas las casas con licencia a la vez.</li></ul>")
RG_FIN = ("<p>Si notas que apuestas más de lo previsto o para recuperar lo perdido, para. Hay ayuda gratuita en <a href=\"https://www.juegoseguro.es\">juegoseguro.es</a> "
          "y en nuestra página de <a href=\"/juego-responsable/\">juego responsable</a>.</p>")


def construir(page, rows, done, fnum, e, fecha_larga, byline, SITE, AUTHOR, ROOT):
    hoy = dt.date.today()
    res, rec = margenes(ROOT, hoy)
    dias_cuotas = cargar_cuotas(ROOT, hoy)
    jor = jornada(ROOT, hoy, dias_cuotas)
    b_wmx, b_jor = bloque_winamax(dias_cuotas, fnum), bloque_jornada(jor, fnum)
    if not b_jor:
        b_jor = "<p>Esta semana football-data.co.uk todavía no ha publicado las cuotas de la próxima jornada; la tabla vuelve en cuanto lo haga.</p>"
    wmx = [r for r in done if r.get("casa") == "winamax.es"]
    picks_txt = (f"De los {len(done)} picks resueltos del histórico, {len(wmx)} se publicaron con cuota de Winamax, con una cuota media de {fnum(sum(r['cuota_f'] for r in wmx) / len(wmx))}."
                 if wmx else "")

    def margen_txt(casa, ref):
        vals = [(res[l][casa][0], res[l][ref][0]) for l in res if casa in res[l] and ref in res[l]]
        if not vals:
            return None
        return (sum(v[0] for v in vals) - sum(v[1] for v in vals)) / len(vals) * 100

    criterios = "".join(f"<li><b>{k}</b>: {v}.</li>" for k, v in CRITERIOS)
    tarjetas = []
    for c in CASAS:
        url = f"casas-de-apuestas/{c['slug']}/"
        n = nota(c)
        d_b365 = margen_txt("BW", "B365") if c.get("margen") else None
        fmt = {"picks_txt": picks_txt,
               "contra_margen": (f"Con todos los partidos de LaLiga y la Premier de la temporada, su margen de cierre queda {fnum(abs(d_b365), 1)} puntos por encima del de Bet365."
                                 if d_b365 and d_b365 > 0.15 else "Fuera de nuestra comparativa, su margen de cierre de la temporada está en línea con el de Bet365.")}
        def F(s):
            for k, v in fmt.items():
                s = s.replace("{" + k + "}", v)
            return s
        margen_temp = ""
        if c.get("margen") and res:
            margen_temp = ("<p>Con toda la temporada se ve mejor. El margen es lo que la casa se queda: si sumas la probabilidad implícita de local, empate y visitante, el exceso sobre el 100 % es su ventaja "
                           "(lo explicamos en <a href=\"/guias/que-es-una-cuota/\">qué es una cuota</a>). Con las cuotas de cierre de todos los partidos de LaLiga y la Premier:</p>"
                           + tabla_margenes(res, fnum)
                           + (f"<p>Y así cerraron los partidos de los últimos días. La primera cifra es la de bwin; la última, la mejor del mercado:</p>{tabla_partidos(rec, fnum)}" if rec else "")
                           + "<p>Con un punto más de margen, por cada 100 € apostados a la larga se pierde alrededor de 1 € más. No decide una apuesta suelta, pero sí un año entero.</p>")
        pagos = ""
        if c.get("pagos"):
            pagos = ('<table class="tbl"><thead><tr><th>Método</th><th>Depósito mínimo</th><th>Retirada: mínimo y plazo</th></tr></thead><tbody>'
                     + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in c["pagos"]) + "</tbody></table>")
        secciones = ""
        for h, html in c["secciones"]:
            html = F(html).replace("{CUOTAS_WMX}", b_wmx).replace("{CUOTAS_JORNADA}", b_jor).replace("{PAGOS}", pagos).replace("{MARGEN_TEMPORADA}", margen_temp)
            secciones += f"<h2>{e(h)}</h2>{html}"
        ver = "".join(f"<li>{F(x)}</li>" for x in c["veredicto"])
        tabla = "".join(f"<tr><th style=\"position:static\">{k}</th><td>{v}</td></tr>" for k, v in c["datos"])
        parciales = " · ".join(f"{k} {fnum(v, 1)}" for k, v in c["notas"].items())
        aviso = f'<div class="box"><p>{AVISO_COMISION}</p></div>' if c.get("afiliado") else ""
        pros = "".join(f"<li>{F(x)}</li>" for x in c["pros"])
        contras = "".join(f"<li>{F(x)}</li>" for x in c["contras"])
        pasos = "".join(f"<li>{x}</li>" for x in c["registro"])
        faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in c["faq"])
        fuentes = " · ".join(f'<a href="{u}" rel="nofollow noopener">{e(t)}</a>' for t, u in c["fuentes"])
        otras = " · ".join(f'<a href="/casas-de-apuestas/{o["slug"]}/">{e(o["nombre"])} opiniones</a>' for o in CASAS if o is not c)
        body = f"""<div class="wrap prose"><h1 style="margin-top:20px">{e(c['nombre'])} <span class="accent">opiniones</span></h1>
{byline()}
{aviso}
<div class="box"><p><b>Veredicto</b></p><ul>{ver}</ul><p><b>Nota Sportia: {fnum(n, 1)}/10</b> · {parciales}</p></div>
<table class="tbl"><tbody>{tabla}</tbody></table>
<p>{_boton(c, e)}</p>
<h2>Pros y contras</h2><p><b>A favor</b></p><ul>{pros}</ul><p><b>En contra</b></p><ul>{contras}</ul>
{secciones}
<h2>Juego responsable en {e(c['nombre'])}</h2>{RG}<p>{e(c['rg_extra'])} Más información en su página de <a href="{c['rg_url']}" rel="nofollow noopener">juego más seguro</a>.</p>{RG_FIN}
<h2>Quién está detrás y licencia</h2><p>{e(c['nombre'])} pertenece a <b>{e(c['titular'])}</b> ({e(c['sede'])}). Licencias DGOJ: {e(c['licencias'])}.</p>
<p>Puedes comprobarlo en el <a href="{BUSCADOR_DGOJ}">buscador oficial de operadores con licencia</a>: escribe el nombre de la empresa y saldrá con su dominio .es. Lo consultamos el {LICENCIAS_COMPROBADAS}.</p>
<h2>Cómo registrarse en {e(c['nombre'])}, paso a paso</h2><p>Hace falta ser mayor de 18 años y residir en España. La casa comprueba tu identidad con los datos del DNI o NIE.</p><ol>{pasos}</ol>
<h2>Cómo puntuamos</h2><p>Puntuamos cuatro áreas sobre 10 con lo que hemos comprobado en la web oficial, en la DGOJ, en nuestra comparativa de cuotas y, cuando la hay, en nuestra propia cuenta. La nota global es la media de las cuatro:</p><ul>{criterios}</ul>
<p>Los bonos no cuentan: cambian cada mes y su regulación está en revisión.</p>
<div class="faq"><h2>Preguntas frecuentes</h2>{faq}</div>
<p style="font-size:14px;color:var(--lav)">Fuentes: {fuentes} · <a href="{BUSCADOR_DGOJ}">Buscador de operadores de la DGOJ</a>.</p>
<p>Más fichas: {otras} · <a href="/casas-de-apuestas/">Comparativa de casas de apuestas</a> · <a href="/metodo/">Cómo elegimos los picks</a></p>
</div>"""
        schema = [{"@type": "Review", "@id": f"{SITE}/{url}#review", "name": f"{c['nombre']} opiniones", "inLanguage": "es-ES",
                   "itemReviewed": {"@type": "Organization", "name": c["nombre"], "legalName": c["empresa"], "url": c["web"]},
                   "author": {k: AUTHOR[k] for k in ("@type", "@id", "name", "url")}, "publisher": {"@id": SITE + "/#org"}, "dateModified": hoy.isoformat(),
                   "reviewRating": {"@type": "Rating", "ratingValue": round(n, 1), "bestRating": 10, "worstRating": 0}},
                  {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}]
        desc = f"Opiniones de {c['nombre']} ({fnum(n, 1)}/10): cuotas comparadas, métodos de pago y plazos, mercados, atención al cliente, licencia DGOJ y registro paso a paso."
        page(url + "index.html", f"{c['nombre']} opiniones: análisis completo de la casa de apuestas | Sportia", desc, body,
             crumbs=[("Casas de apuestas", "/casas-de-apuestas/"), (c["nombre"], "/" + url)], schema=schema)
        tarjetas.append((c, n))

    # ---------- comparativa ----------
    filas = "".join(f"<tr><td><a href=\"/casas-de-apuestas/{c['slug']}/\"><b>{e(c['nombre'])}</b></a></td><td>{e(c['empresa'])}</td>"
                    f"<td>{fnum(c['notas']['Cuotas'], 1)}</td><td>{fnum(c['notas']['Pagos'], 1)}</td><td>{fnum(c['notas']['Atención'], 1)}</td>"
                    f"<td><b>{fnum(n, 1)}/10</b></td></tr>" for c, n in sorted(tarjetas, key=lambda x: -x[1]))
    ops = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in OPERADORES_DGOJ)
    margen = ""
    if res:
        margen = ("<p>Para bwin y Bet365 también tenemos la temporada entera, con las cuotas de cierre de todos los partidos de LaLiga y la Premier de esta temporada "
                  "(datos públicos de football-data.co.uk, actualizados cada día):</p>" + tabla_margenes(res, fnum) +
                  "<p>La fila de la mejor cuota del mercado enseña lo que se gana comparando: quien coge siempre la cuota más alta reduce el margen a menos de la mitad.</p>")
    faq = [("¿Cuántas casas de apuestas legales hay en España?", f"A {LICENCIAS_COMPROBADAS}, el buscador de la DGOJ muestra {len(OPERADORES_DGOJ) + 1} empresas con licencia de apuestas deportivas de contrapartida; {len(OPERADORES_DGOJ)} tienen web de juego activa."),
           ("¿Cómo sé si una casa de apuestas es legal?", "Su dominio termina en .es, muestra el sello de juego seguro y la empresa aparece en el buscador de operadores con licencia de ordenacionjuego.es."),
           ("¿Qué casa de apuestas paga mejores cuotas?", "De las tres que analizamos, bwin suele tener el margen más bajo en 1X2. Cambia por partido y por mercado, así que conviene comparar: la tabla de esta página se actualiza cada día."),
           ("¿Por qué Sportia usa Winamax para las cuotas?", "Porque una sola casa de referencia hace que el histórico se pueda comparar día a día, y Winamax cubre todas las competiciones y mercados que analizamos. Si otra casa paga más, lo decimos."),
           ("¿Sportia cobra de las casas?", "Hoy no tenemos acuerdos con ninguna. Si en el futuro los hay, los enlaces irán marcados y cada página lo avisará. El análisis no depende de la casa.")]
    faq_html = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faq)
    page("casas-de-apuestas/index.html", "Casas de apuestas legales en España: comparativa y opiniones | Sportia",
         "Comparativa de casas de apuestas con licencia DGOJ: Winamax, Codere y bwin con cuotas actualizadas cada día, pagos, atención y nota. Y la lista oficial de operadores legales.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">Casas de apuestas <span class="accent">legales en España</span></h1>
{byline()}
<p>En España solo pueden ofrecer apuestas las empresas con licencia de la <b>Dirección General de Ordenación del Juego (DGOJ)</b>. Aquí analizamos a fondo nuestra casa de referencia y otras dos que conviene comparar, con datos que se pueden comprobar: licencia, cuotas que se actualizan cada día, pagos y atención al cliente.</p>
<h2>Las casas que analizamos, con nota</h2><p>Cada pick de Sportia se publica con la cuota de <b>Winamax</b>. Analizamos también <b>Codere</b> y <b>bwin</b> para que puedas comparar. Así quedan después de analizarlas:</p>
<table class="tbl"><thead><tr><th>Casa</th><th>Empresa con licencia</th><th>Cuotas</th><th>Pagos</th><th>Atención</th><th>Nota</th></tr></thead><tbody>{filas}</tbody></table>
<p>bwin gana en cuotas y herramientas, Codere en atención y pagos, y Winamax en app y en lo rápido que valida la cuenta. Que Winamax sea nuestra referencia no la hace la mejor en todo, y lo decimos.</p>
<h2>Qué casa paga más: cuotas actualizadas cada día</h2>{b_jor}
{margen}
{("<h3>Winamax frente al mercado de referencia</h3>" + b_wmx) if b_wmx else ""}
<h2>Cómo analizamos una casa</h2><p>Puntuamos cuatro áreas sobre 10 y la nota global es la media:</p><ul>{criterios}</ul>
<p>Además comprobamos la licencia en la DGOJ y las herramientas de juego responsable. Los bonos no entran en la nota: cambian cada mes y su regulación está en revisión.</p>
<h2>Lista oficial de casas con licencia</h2><p>Estas son las empresas con licencia de apuestas deportivas de contrapartida en el <a href="{BUSCADOR_DGOJ}">buscador de la DGOJ</a>, consultado el {LICENCIAS_COMPROBADAS}. Que una casa esté aquí significa que es legal, no que la recomendemos.</p>
<details><summary style="cursor:pointer;color:var(--lime);font-weight:700">Ver las {len(OPERADORES_DGOJ)} casas con web de apuestas</summary>
<table class="tbl"><thead><tr><th>Empresa</th><th>Web principal</th></tr></thead><tbody>{ops}</tbody></table></details>
<div class="faq"><h2>Preguntas frecuentes</h2>{faq_html}</div>
<p>Sigue con <a href="/guias/que-es-una-cuota/">qué es una cuota y cómo se lee</a>, <a href="/guias/">nuestras guías</a> o el <a href="/historico/">histórico de picks</a>.</p></div>""",
         crumbs=[("Casas de apuestas", "/casas-de-apuestas/")],
         schema=[{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
                 {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/casas-de-apuestas/{c['slug']}/", "name": c["nombre"]} for i, (c, _) in enumerate(tarjetas)]}])
