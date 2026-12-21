
import re


# ============================================================
# UTILIDADES
# ============================================================

def numero(texto):
    """Extrae importes como 35000, 35,000, 35.000 o S/ 35000."""
    m = re.search(r"(-?\d[\d.,]*)", (texto or "").replace(" ", ""))

    if not m:
        return None

    raw = m.group(1)

    if re.fullmatch(r"-?\d{1,3}([.,]\d{3})+", raw):
        raw = raw.replace(",", "").replace(".", "")
    elif "," in raw and "." in raw:
        if raw.rfind(",") > raw.rfind("."):
            raw = raw.replace(".", "").replace(",", ".")
        else:
            raw = raw.replace(",", "")
    else:
        raw = raw.replace(",", ".")

    try:
        return float(raw)
    except ValueError:
        return None


def moneda_texto(n, moneda):
    simbolo = "US$" if moneda == "USD" else "S/"
    return f"{simbolo} {n:,.2f}"


# ============================================================
# 1. ANÁLISIS DE INVERSIÓN
# ============================================================

def es_inversion(t):
    t = t.lower()

    claves = [
        "quiero invertir",
        "analizar una inversión",
        "analizar una inversion",
        "me conviene comprar",
        "quiero comprar para vender",
        "oportunidad de inversión",
        "oportunidad de inversion",
        "regatear",
        "negociar precio",
        "reventa"
    ]

    return any(k in t for k in claves)


def tipo_activo(t):
    t = t.lower()

    grupos = [
        ("inmueble", ["casa", "departamento", "depa", "terreno", "local", "inmueble"]),
        ("vehiculo", ["auto", "carro", "vehículo", "vehiculo", "moto", "camioneta"]),
        ("maquinaria", ["máquina", "maquina", "equipo", "herramienta"]),
        ("mercaderia", ["producto", "mercadería", "mercaderia", "stock", "lote", "reventa"]),
        ("negocio", ["negocio", "empresa", "tienda", "restaurante"]),
        ("tecnologia", ["software", "tecnología", "tecnologia", "computadora", "laptop"])
    ]

    for nombre, palabras in grupos:
        if any(p in t for p in palabras):
            return nombre

    return "otro"


def compradores(tipo):
    return {
        "inmueble": "familias, inversionistas inmobiliarios, compradores para alquiler o personas que buscan la zona",
        "vehiculo": "usuarios finales, conductores independientes, pequeñas empresas o revendedores especializados",
        "maquinaria": "talleres, MYPE del rubro, emprendedores productivos o empresas que necesiten ampliar capacidad",
        "mercaderia": "consumidor final, comercios minoristas, distribuidores o empresas del nicho",
        "negocio": "emprendedores del rubro, competidores, operadores que quieran expandirse o inversionistas",
        "tecnologia": "profesionales, estudiantes, MYPE o empresas con esa necesidad tecnológica",
        "otro": "el comprador dependerá del uso del activo; primero debemos definir quién obtiene más valor de él"
    }[tipo]


def iniciar_inversion():
    return {
        "mensaje": "Empecemos el diagnóstico de inversión. ¿Qué estás pensando comprar o financiar?",
        "opciones": [
            "Casa o departamento",
            "Terreno",
            "Negocio",
            "Productos para reventa",
            "Maquinaria",
            "Vehículo"
        ],
        "estado": {"flujo": "inversion", "paso": "activo"}
    }


def flujo_inversion(consulta, estado):
    paso = estado.get("paso", "activo")

    if paso == "activo":
        estado.update(
            activo=consulta,
            tipo=tipo_activo(consulta),
            paso="moneda"
        )

        return {
            "mensaje": "¿En qué moneda estás evaluando la operación?",
            "opciones": ["Soles", "Dólares"],
            "estado": estado
        }

    if paso == "moneda":
        moneda = (
            "USD"
            if any(x in consulta.lower() for x in ["dól", "dol", "usd"])
            else "PEN"
        )

        estado.update(moneda=moneda, paso="pedido")

        return {
            "mensaje": "¿Cuál es el precio que pide actualmente el vendedor?",
            "opciones": [],
            "estado": estado
        }

    if paso == "pedido":
        n = numero(consulta)

        if n is None or n <= 0:
            return {
                "mensaje": "No pude reconocer el importe. Por ejemplo, escribe 40000.",
                "opciones": [],
                "estado": estado
            }

        estado.update(precio_pedido=n, paso="negociado")

        return {
            "mensaje": "¿A qué precio crees que podrías negociarlo o a qué precio ya te lo dejaron?",
            "opciones": [],
            "estado": estado
        }

    if paso == "negociado":
        n = numero(consulta)

        if n is None or n <= 0:
            return {
                "mensaje": "Escribe el precio negociado como un número, por ejemplo 35000.",
                "opciones": [],
                "estado": estado
            }

        estado.update(precio_negociado=n, paso="referencia")

        return {
            "mensaje": "¿Cuál sería un precio de venta REALISTA según operaciones o anuncios comparables? Si aún no lo sabes, escribe 0.",
            "opciones": [],
            "estado": estado
        }

    if paso == "referencia":
        n = numero(consulta)

        if n is None or n < 0:
            return {
                "mensaje": "Escribe un importe de referencia o 0 si todavía no lo conoces.",
                "opciones": [],
                "estado": estado
            }

        estado.update(precio_reventa=n, paso="costos")

        return {
            "mensaje": "¿Cuánto estimas en costos adicionales totales? Incluye mejoras, trámites, transporte, comisiones, publicidad, impuestos aplicables u otros. Si no sabes, escribe 0.",
            "opciones": [],
            "estado": estado
        }

    if paso == "costos":
        costos = numero(consulta)

        if costos is None or costos < 0:
            return {
                "mensaje": "Escribe los costos estimados como un número o 0.",
                "opciones": [],
                "estado": estado
            }

        pedido = estado["precio_pedido"]
        entrada = estado["precio_negociado"]
        reventa = estado["precio_reventa"]
        moneda = estado["moneda"]

        descuento = pedido - entrada
        pct_desc = descuento / pedido * 100 if pedido else 0
        inversion = entrada + costos

        detalle = [
            f"Precio pedido: {moneda_texto(pedido, moneda)}.",
            f"Precio negociado: {moneda_texto(entrada, moneda)}.",
            f"Descuento frente al precio pedido: {moneda_texto(descuento, moneda)} ({pct_desc:.1f}%).",
            f"Inversión estimada incluyendo costos declarados: {moneda_texto(inversion, moneda)}."
        ]

        if reventa > 0:
            ganancia = reventa - inversion
            roi = ganancia / inversion * 100 if inversion else 0
            margen = ganancia / reventa * 100 if reventa else 0

            detalle += [
                f"Precio de salida usado para el escenario: {moneda_texto(reventa, moneda)}.",
                f"Resultado potencial antes de costos no incluidos: {moneda_texto(ganancia, moneda)}.",
                f"ROI estimado del escenario: {roi:.1f}%.",
                f"Margen sobre la venta estimada: {margen:.1f}%."
            ]
        else:
            detalle.append(
                "Aún no podemos calcular ganancia ni ROI porque falta validar un precio realista de salida."
            )

        detalle += [
            f"Compradores que podrías investigar: {compradores(estado.get('tipo', 'otro'))}.",
            "Antes de invertir: valida documentación, estado del activo, demanda real, liquidez, costos omitidos y precios comparables.",
            "Los resultados son estimaciones basadas en los importes proporcionados, no una garantía de rentabilidad."
        ]

        return {
            "mensaje": "Diagnóstico preliminar de la oportunidad:",
            "detalle": detalle,
            "opciones": [
                "Analizar otra inversión",
                "Analizar un problema público",
                "Tengo otro problema"
            ],
            "estado": {}
        }

    return iniciar_inversion()


# ============================================================
# 2. GESTIÓN PÚBLICA Y ASUNTOS CIUDADANOS
# ============================================================

def es_problema_publico(t):
    t = t.lower()

    claves = [
        "problema público", "problema publico",
        "fiscalizar", "fiscalización", "fiscalizacion",
        "autoridad", "municipalidad", "ministerio",
        "entidad pública", "entidad publica",
        "funcionario", "servidor público", "servidor publico",
        "trámite", "tramite", "servicio público", "servicio publico",
        "obra pública", "obra publica", "ciudadano",
        "gestión pública", "gestion publica"
    ]

    return any(k in t for k in claves)


def iniciar_publico():
    return {
        "mensaje": "Analicemos el problema público. Primero necesito entender los hechos. ¿Qué ocurrió? Describe el problema de forma concreta.",
        "opciones": [],
        "estado": {"flujo": "publico", "paso": "hecho"}
    }


def flujo_publico(consulta, estado):
    paso = estado.get("paso", "hecho")

    if paso == "hecho":
        estado.update(hecho=consulta, paso="desde_cuando")

        return {
            "mensaje": "¿Desde cuándo ocurre y con qué frecuencia pasa? Si conoces fechas aproximadas, inclúyelas.",
            "opciones": [],
            "estado": estado
        }

    if paso == "desde_cuando":
        estado.update(desde_cuando=consulta, paso="entidad")

        return {
            "mensaje": "¿Qué entidad, autoridad, oficina o servicio público está relacionado con el problema?",
            "opciones": [],
            "estado": estado
        }

    if paso == "entidad":
        estado.update(entidad=consulta, paso="afectados")

        return {
            "mensaje": "¿A quiénes afecta y qué consecuencia genera? Por ejemplo: demora, gasto, riesgo, falta de atención, perjuicio al barrio o uso ineficiente de recursos.",
            "opciones": [],
            "estado": estado
        }

    if paso == "afectados":
        estado.update(afectados=consulta, paso="evidencia")

        return {
            "mensaje": "¿Qué evidencia tienes o podrías conseguir? Ejemplos: fotos, videos, documentos, cargos, resoluciones, correos, recibos, respuestas oficiales, fechas o enlaces públicos.",
            "opciones": [
                "Tengo documentos",
                "Tengo fotos o videos",
                "Solo tengo lo observado",
                "Tengo varias evidencias"
            ],
            "estado": estado
        }

    if paso == "evidencia":
        estado.update(evidencia=consulta, paso="gestion_previa")

        return {
            "mensaje": "¿Ya presentaste una solicitud, reclamo, pedido de información o comunicación ante alguna entidad? Cuéntame qué hiciste y qué respuesta recibiste. Si no hiciste nada, escribe: todavía no.",
            "opciones": [],
            "estado": estado
        }

    if paso == "gestion_previa":
        estado.update(gestion_previa=consulta, paso="resultado")

        detalle = [
            "1. HECHO: redactar qué ocurrió sin opiniones innecesarias, indicando lugar y situación.",
            f"2. TIEMPO: registrar desde cuándo ocurre: {estado.get('desde_cuando', 'por precisar')}.",
            f"3. ENTIDAD RELACIONADA: {estado.get('entidad', 'por identificar')}.",
            f"4. AFECTACIÓN: {estado.get('afectados', 'por precisar')}.",
            f"5. EVIDENCIA DISPONIBLE: {estado.get('evidencia', 'por ordenar')}.",
            f"6. GESTIONES PREVIAS: {estado.get('gestion_previa', 'por precisar')}.",
            "7. SIGUIENTE PASO: verificar qué entidad tiene competencia y elegir el canal institucional apropiado según corresponda.",
            "8. SEGUIMIENTO: guardar cargo, número de expediente, fecha de presentación, plazo de respuesta y resultado."
        ]

        return {
            "mensaje": "Con lo que me has contado, BizzSoft puede organizar el caso en una ficha de vigilancia ciudadana:",
            "detalle": detalle,
            "opciones": [
                "Quiero ordenar mis evidencias",
                "Quiero preparar el seguimiento",
                "Analizar una inversión",
                "Tengo otro problema"
            ],
            "estado": {"flujo": "publico", "paso": "resultado", **estado}
        }

    if paso == "resultado":
        q = consulta.lower()

        if "ordenar" in q and "evid" in q:
            return {
                "mensaje": "Ordena cada evidencia con una ficha simple. Así será más fácil preparar una solicitud o sustentar el seguimiento.",
                "detalle": [
                    "Fecha y hora.",
                    "Lugar.",
                    "Qué ocurrió.",
                    "Entidad o autoridad relacionada.",
                    "Tipo de evidencia.",
                    "Nombre del archivo o número de documento.",
                    "Qué demuestra esa evidencia.",
                    "Estado: pendiente, presentado, respondido o cerrado."
                ],
                "opciones": [
                    "Quiero preparar el seguimiento",
                    "Analizar otro problema público",
                    "Analizar una inversión"
                ],
                "estado": estado
            }

        if "seguimiento" in q:
            return {
                "mensaje": "Para el seguimiento, crea una línea de tiempo y evita perder la trazabilidad del caso.",
                "detalle": [
                    "Fecha del hecho u observación.",
                    "Fecha de cada presentación.",
                    "Entidad y oficina receptora.",
                    "Número de expediente o cargo.",
                    "Plazo informado o aplicable.",
                    "Respuesta recibida.",
                    "Pendiente siguiente y fecha de control."
                ],
                "opciones": [
                    "Quiero ordenar mis evidencias",
                    "Analizar otro problema público",
                    "Analizar una inversión"
                ],
                "estado": estado
            }

        if "otro problema público" in q or "otro problema publico" in q:
            return iniciar_publico()

    return iniciar_publico()


# ============================================================
# 3. BIZZSOFT ANTIFRAUDE
# ============================================================

def es_posible_fraude(t):
    t = t.lower()

    claves = [
        "posible fraude", "fraude digital",
        "me quieren estafar", "me estafaron",
        "estafa", "phishing",
        "página falsa", "pagina falsa",
        "suplantación", "suplantacion",
        "anuncio falso", "publicidad engañosa",
        "inversión falsa", "inversion falsa",
        "venta falsa", "compra falsa", "perfil falso"
    ]

    return any(k in t for k in claves)


def iniciar_antifraude():
    return {
        "mensaje": "Analicemos el posible fraude sin interactuar con el sospechoso ni acceder a sistemas ajenos. ¿Qué ocurrió o qué te hizo desconfiar?",
        "opciones": [
            "Página o enlace sospechoso",
            "Anuncio o Marketplace",
            "Suplantación de identidad",
            "Inversión sospechosa",
            "Mensaje o correo sospechoso"
        ],
        "estado": {"flujo": "antifraude", "paso": "hecho"}
    }


def flujo_antifraude(consulta, estado):
    paso = estado.get("paso", "hecho")

    if paso == "hecho":
        estado.update(hecho=consulta, paso="canal")

        return {
            "mensaje": "¿Dónde ocurrió o por qué canal llegó? Por ejemplo: Facebook Marketplace, WhatsApp, Instagram, correo, web, llamada u otro.",
            "opciones": [
                "Facebook Marketplace",
                "WhatsApp",
                "Instagram",
                "Correo",
                "Página web",
                "Otro"
            ],
            "estado": estado
        }

    if paso == "canal":
        estado.update(canal=consulta, paso="evidencia")

        return {
            "mensaje": "¿Qué evidencia tienes disponible? No compartas contraseñas, códigos de verificación ni datos bancarios completos.",
            "opciones": [
                "URL o dominio",
                "Capturas",
                "Número o perfil",
                "Comprobante de pago",
                "Correos o mensajes",
                "Varias evidencias"
            ],
            "estado": estado
        }

    if paso == "evidencia":
        estado.update(evidencia=consulta, paso="pago")

        return {
            "mensaje": "¿Llegaste a enviar dinero, datos personales, credenciales o códigos de verificación? Describe solo lo necesario y evita publicar información sensible.",
            "opciones": [
                "No envié nada",
                "Envié dinero",
                "Compartí datos",
                "Compartí una credencial o código",
                "No estoy seguro"
            ],
            "estado": estado
        }

    if paso == "pago":
        estado.update(pago=consulta, paso="resultado")

        detalle = [
            f"1. HECHO REPORTADO: {estado.get('hecho', 'por precisar')}.",
            f"2. CANAL: {estado.get('canal', 'por precisar')}.",
            f"3. EVIDENCIA DISPONIBLE: {estado.get('evidencia', 'por ordenar')}.",
            f"4. EXPOSICIÓN DECLARADA: {estado.get('pago', 'por precisar')}.",
            "5. PRESERVAR: guarda capturas completas, URL exacta, fecha, hora, nombre del perfil o comercio y comprobantes.",
            "6. VERIFICAR: contrasta dominio, identidad del vendedor o empresa, canales oficiales y consistencia de la oferta.",
            "7. CONTENER: si compartiste credenciales o códigos, cambia contraseñas desde el servicio oficial, activa autenticación en dos pasos y contacta al banco cuando corresponda.",
            "8. REPORTAR: utiliza los mecanismos de la plataforma, entidad financiera y autoridades competentes según el caso."
        ]

        return {
            "mensaje": "Diagnóstico defensivo inicial del posible fraude:",
            "detalle": detalle,
            "opciones": [
                "Quiero ordenar mis evidencias",
                "Analizar otro posible fraude",
                "Quiero mejorar mi ciberseguridad",
                "Tengo otro problema"
            ],
            "estado": {"flujo": "antifraude", "paso": "resultado", **estado}
        }

    if paso == "resultado":
        q = consulta.lower()

        if "ordenar" in q and "evid" in q:
            return {
                "mensaje": "Organiza la evidencia en una línea de tiempo para que sea útil al reportar el caso.",
                "detalle": [
                    "Fecha y hora del contacto o anuncio.",
                    "Canal y URL, perfil o teléfono involucrado.",
                    "Qué ofrecían o solicitaban.",
                    "Capturas y archivos originales.",
                    "Comprobantes o movimientos relacionados.",
                    "Acciones tomadas: bloqueo, reporte o contacto con el banco.",
                    "Número de reporte, expediente o constancia si existe."
                ],
                "opciones": [
                    "Analizar otro posible fraude",
                    "Analizar un problema público",
                    "Analizar una inversión"
                ],
                "estado": estado
            }

        if "otro posible fraude" in q:
            return iniciar_antifraude()

    return iniciar_antifraude()


# ============================================================
# 4. DIAGNÓSTICO EMPRESARIAL
# ============================================================

def categoria_problema(t):
    t = t.lower()

    grupos = [
        ("ventas", [
            "venta", "cliente", "cotiza", "pedido",
            "marketing", "leads", "vender", "comercial"
        ]),
        ("inventario", [
            "inventario", "stock", "almacén",
            "almacen", "existencia", "mercadería", "mercaderia"
        ]),
        ("atencion", [
            "atención", "atencion", "whatsapp",
            "reserva", "cita", "consulta", "respuesta",
            "reclamo"
        ]),
        ("tareas", [
            "demora", "tiempo", "manual",
            "excel", "repetitiv", "automatiz",
            "registro", "digitación", "digitacion"
        ]),
        ("costos", [
            "costo", "gasto", "presupuesto",
            "pérdida", "perdida", "rentabilidad"
        ]),
        ("seguridad", [
            "ciber", "seguridad", "phishing",
            "hackeo", "vulnerabilidad", "fraude"
        ]),
        ("personal", [
            "personal", "empleado", "trabajador",
            "capacitación", "capacitacion",
            "coordinación", "coordinacion"
        ]),
        ("gestion", [
            "organización", "organizacion",
            "administración", "administracion",
            "planificación", "planificacion",
            "control", "supervisión", "supervision",
            "gestión", "gestion"
        ])
    ]

    for categoria, claves in grupos:
        if any(clave in t for clave in claves):
            return categoria

    return "general"


# Las alternativas no son recomendaciones automáticas.
# Se utilizan para orientar la evaluación según la necesidad.

SOLUCIONES = {
    "ventas": {
        "problema": "Posibles dificultades para captar clientes, atender consultas o concretar ventas.",
        "gestion": "Revisar la estrategia comercial, los canales de captación, la atención, los precios y el seguimiento de oportunidades.",
        "tecnologia": "Evaluar herramientas CRM, registro de prospectos, cotización digital y seguimiento automatizado.",
        "ambas": "Organizar la gestión comercial e incorporar herramientas que permitan registrar, atender y dar seguimiento a los potenciales clientes.",
        "indicador": "Clientes potenciales atendidos, tiempo de respuesta, cotizaciones realizadas y porcentaje de ventas concretadas."
    },

    "inventario": {
        "problema": "Posibles dificultades para controlar existencias, compras, almacenamiento o movimientos de productos.",
        "gestion": "Revisar el método de registro, responsables, organización del almacén y criterios de reposición.",
        "tecnologia": "Evaluar herramientas de inventario, códigos de identificación, alertas y reportes.",
        "ambas": "Ordenar el control de existencias y apoyarlo con herramientas digitales que reduzcan errores y faciliten el seguimiento.",
        "indicador": "Diferencias de inventario, faltantes, productos inmovilizados y tiempo para localizar existencias."
    },

    "atencion": {
        "problema": "Posibles demoras, consultas sin respuesta o falta de seguimiento a clientes.",
        "gestion": "Definir responsables, criterios de atención, prioridades y mecanismos de seguimiento.",
        "tecnologia": "Evaluar bandejas de atención, formularios, CRM, respuestas asistidas y recordatorios.",
        "ambas": "Organizar la atención y utilizar herramientas digitales para registrar solicitudes y controlar su seguimiento.",
        "indicador": "Tiempo de primera respuesta, solicitudes pendientes, reclamos y satisfacción del cliente."
    },

    "tareas": {
        "problema": "Actividades manuales, repetitivas o que consumen demasiado tiempo.",
        "gestion": "Revisar la distribución de responsabilidades, eliminar actividades innecesarias y simplificar la forma de trabajo.",
        "tecnologia": "Evaluar automatización, formularios digitales, integración de datos o generación automática de documentos.",
        "ambas": "Simplificar la forma de trabajo y automatizar únicamente las tareas que realmente lo justifiquen.",
        "indicador": "Tiempo por actividad, errores, tareas pendientes y horas dedicadas."
    },

    "costos": {
        "problema": "Posibles gastos elevados, pérdidas o utilización ineficiente de recursos.",
        "gestion": "Revisar gastos, compras, proveedores, asignación de recursos y controles administrativos.",
        "tecnologia": "Evaluar herramientas de control de gastos, reportes y análisis de información.",
        "ambas": "Mejorar los controles administrativos y utilizar herramientas para identificar desviaciones y oportunidades de ahorro.",
        "indicador": "Gastos por actividad, desviaciones presupuestarias, pérdidas y costo por operación."
    },

    "seguridad": {
        "problema": "Posibles riesgos de seguridad física, organizacional o digital.",
        "gestion": "Revisar responsabilidades, controles, protocolos, capacitación y medidas preventivas.",
        "tecnologia": "Evaluar controles de acceso, copias de seguridad, monitoreo y medidas técnicas de protección.",
        "ambas": "Fortalecer las medidas organizativas y complementarlas con controles tecnológicos cuando corresponda.",
        "indicador": "Incidentes, riesgos identificados, controles aplicados y cumplimiento de medidas preventivas."
    },

    "personal": {
        "problema": "Posibles dificultades de coordinación, distribución de responsabilidades o desempeño del equipo.",
        "gestion": "Revisar funciones, responsabilidades, comunicación interna, capacitación y distribución del trabajo.",
        "tecnologia": "Evaluar herramientas de asignación de actividades, comunicación y seguimiento.",
        "ambas": "Mejorar la coordinación del equipo y utilizar herramientas para organizar y supervisar las actividades.",
        "indicador": "Actividades completadas, retrasos, retrabajos y cumplimiento de responsabilidades."
    },

    "gestion": {
        "problema": "Posibles dificultades de organización, planificación, supervisión o control.",
        "gestion": "Revisar la estructura de responsabilidades, criterios de trabajo, planificación y mecanismos de control.",
        "tecnologia": "Evaluar herramientas de planificación, reportes e indicadores de seguimiento.",
        "ambas": "Fortalecer la organización y utilizar herramientas que faciliten la planificación y el control.",
        "indicador": "Actividades cumplidas, pendientes, tiempos de atención y cumplimiento de objetivos."
    },

    "general": {
        "problema": "Necesidad empresarial pendiente de precisar.",
        "gestion": "Revisar la organización, responsabilidades, recursos y forma actual de atender la necesidad.",
        "tecnologia": "Evaluar si alguna herramienta digital puede resolver una dificultad concreta.",
        "ambas": "Combinar mejoras organizativas y herramientas digitales únicamente cuando ambas aporten valor.",
        "indicador": "Definir un indicador relacionado con el problema real y medirlo antes y después de cualquier mejora."
    }
}


def evaluar_enfoque(estado):
    """
    Orienta el tipo de solución.
    No sustituye una evaluación profesional del caso.
    """

    texto = " ".join([
        estado.get("problema", ""),
        estado.get("situacion_actual", ""),
        estado.get("impacto", ""),
        estado.get("intentos", "")
    ]).lower()

    palabras_tecnologia = [
        "muchos registros", "miles de datos",
        "duplicado", "duplicados", "integrar sistemas",
        "sistema actual falla", "software no funciona",
        "automatizar", "automatización",
        "automatizacion", "demasiados datos"
    ]

    palabras_gestion = [
        "no hay responsables", "desorganizado",
        "desorganización", "desorganizacion",
        "falta de coordinación", "falta de coordinacion",
        "no existe planificación", "no existe planificacion",
        "no hay control", "no hay procedimiento",
        "falta de capacitación", "falta de capacitacion",
        "no se cumplen las funciones"
    ]

    necesita_tecnologia = any(p in texto for p in palabras_tecnologia)
    necesita_gestion = any(p in texto for p in palabras_gestion)

    if necesita_tecnologia and necesita_gestion:
        return "ambas"

    if necesita_tecnologia:
        return "tecnologia"

    if necesita_gestion:
        return "gestion"

    # Si todavía no hay evidencia suficiente, se prioriza
    # revisar la gestión antes de recomendar desarrollar software.
    return "gestion"


def iniciar_diagnostico(consulta):
    return {
        "mensaje": "Para entender tu necesidad, primero cuéntame: ¿a qué se dedica tu negocio o empresa y qué productos o servicios ofrece?",
        "opciones": [],
        "estado": {
            "flujo": "diagnostico",
            "paso": "negocio",
            "solicitud_inicial": consulta[:500]
        }
    }


def flujo_diagnostico(consulta, estado):
    paso = estado.get("paso", "negocio")
    consulta = consulta.strip()

    if len(consulta) < 3:
        return {
            "mensaje": "¿Puedes darme un poco más de detalle? Así evitaré recomendarte algo que no necesitas.",
            "opciones": [],
            "estado": estado
        }

    if paso == "negocio":
        estado["negocio"] = consulta[:500]
        estado["paso"] = "problema"

        return {
            "mensaje": "¿Qué problema concreto quieres resolver? Cuéntame qué está ocurriendo actualmente en tu negocio.",
            "opciones": [],
            "estado": estado
        }

    if paso == "problema":
        estado["problema"] = consulta[:800]

        estado["categoria"] = categoria_problema(
            consulta + " " + estado.get("solicitud_inicial", "")
        )

        estado["paso"] = "actual"

        return {
            "mensaje": "¿Cómo realizan actualmente esa actividad? Por ejemplo: mediante Excel, WhatsApp, documentos físicos, reuniones, personal encargado o algún sistema.",
            "opciones": [],
            "estado": estado
        }

    if paso == "actual":
        estado["situacion_actual"] = consulta[:600]
        estado["paso"] = "impacto"

        return {
            "mensaje": "¿Qué consecuencias genera esta situación? Por ejemplo: pérdida de clientes, mayores gastos, demoras, errores, riesgos o falta de control. Si puedes, indica cuánto tiempo o dinero representa.",
            "opciones": [],
            "estado": estado
        }

    if paso == "impacto":
        estado["impacto"] = consulta[:600]
        estado["paso"] = "intentos"

        return {
            "mensaje": "¿Qué han intentado hacer hasta ahora para solucionar este problema? ¿Qué funcionó y qué sigue fallando? Si no han intentado nada, puedes indicarlo.",
            "opciones": [],
            "estado": estado
        }

    if paso == "intentos":
        estado["intentos"] = consulta[:600]
        estado["paso"] = "resultado"

        cat = estado.get("categoria", "general")
        solucion = SOLUCIONES.get(cat, SOLUCIONES["general"])

        enfoque = evaluar_enfoque(estado)

        if enfoque == "gestion":
            recomendacion = solucion["gestion"]
            tipo = "GESTIÓN"

        elif enfoque == "tecnologia":
            recomendacion = solucion["tecnologia"]
            tipo = "TECNOLOGÍA"

        else:
            recomendacion = solucion["ambas"]
            tipo = "GESTIÓN + TECNOLOGÍA"

        detalle = [
            "NEGOCIO: " + estado.get("negocio", "Por precisar"),
            "PROBLEMA DESCRITO: " + estado.get("problema", "Por precisar"),
            "SITUACIÓN ACTUAL: " + estado.get("situacion_actual", "Por precisar"),
            "IMPACTO DECLARADO: " + estado.get("impacto", "Por precisar"),
            "ACCIONES REALIZADAS: " + estado.get("intentos", "Por precisar"),
            "",
            "OPORTUNIDAD IDENTIFICADA: " + solucion["problema"],
            "ENFOQUE PRELIMINAR: " + tipo,
            "ALTERNATIVA RECOMENDADA: " + recomendacion,
            "",
            "OTRAS ALTERNATIVAS A EVALUAR:",
            "GESTIÓN: " + solucion["gestion"],
            "TECNOLOGÍA: " + solucion["tecnologia"],
            "GESTIÓN + TECNOLOGÍA: " + solucion["ambas"],
            "",
            "CÓMO EVALUAR LA MEJORA: " + solucion["indicador"],
            "",
            "Esta recomendación es preliminar. Antes de definir una solución, BizzSoft debe validar las causas, los recursos disponibles y la viabilidad de las alternativas."
        ]

        return {
            "mensaje": "Hemos identificado una posible oportunidad de mejora. Esta es nuestra evaluación preliminar:",
            "detalle": detalle,
            "opciones": [
                "Quiero hablar con BizzSoft",
                "Tengo otro problema",
                "Analizar una inversión",
                "Analizar un problema público"
            ],
            "estado": estado
        }

    if paso == "resultado":
        return {
            "mensaje": "Podemos continuar evaluando tu necesidad. Para solicitar una atención de BizzSoft, utiliza el botón de contacto o la sección Contacto de nuestra página.",
            "opciones": [
                "Tengo otro problema",
                "Analizar una inversión",
                "Analizar un problema público"
            ],
            "estado": estado
        }

    return iniciar_diagnostico(consulta)


# ============================================================
# 5. FUNCIÓN PRINCIPAL DEL ASISTENTE
# ============================================================

def responder(consulta, estado=None):
    consulta = (consulta or "").strip()[:1200]
    estado = dict(estado or {})

    if not consulta:
        return {
            "mensaje": "Cuéntame qué necesidad o problema quieres resolver. Puede estar relacionado con un negocio, una entidad pública, una inversión o seguridad digital.",
            "opciones": [
                "Tengo un problema en mi negocio",
                "Analizar una inversión",
                "Analizar un problema público",
                "Analizar posible fraude"
            ],
            "estado": {}
        }

    q = consulta.lower()

    # Solicitudes generales para reiniciar el diagnóstico.
    if "otro problema" in q and estado.get("paso") != "resultado":
        return iniciar_diagnostico("")

    if "hablar con bizsoft" in q or "solicitar implementación" in q:
        return {
            "mensaje": "Para que el equipo de BizzSoft pueda atenderte, utiliza el botón de contacto o la sección Contacto y déjanos tu nombre, correo o teléfono junto con un resumen de tu necesidad.",
            "opciones": ["Tengo otro problema"],
            "estado": estado
        }

    # Continuar un flujo que ya se inició.
    if estado.get("flujo") == "inversion":
        return flujo_inversion(consulta, estado)

    if estado.get("flujo") == "publico":
        return flujo_publico(consulta, estado)

    if estado.get("flujo") == "antifraude":
        return flujo_antifraude(consulta, estado)

    if estado.get("flujo") == "diagnostico":
        return flujo_diagnostico(consulta, estado)

    # Identificar qué tipo de necesidad desea atender.
    if es_posible_fraude(consulta):
        return iniciar_antifraude()

    if es_inversion(consulta):
        return iniciar_inversion()

    if es_problema_publico(consulta):
        return iniciar_publico()

    # Si no coincide con otro módulo, iniciar diagnóstico general.
    return iniciar_diagnostico(consulta)
