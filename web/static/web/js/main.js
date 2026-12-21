
// ============================================================
// BizzSoft | JavaScript principal
// Mantiene WhatsApp, formulario, predictor, filtros y casos.
// ============================================================

"use strict";

// WhatsApp Business de BizzSoft
const WHATSAPP_NUMBER = "51989436441";
const WHATSAPP_BASE = `https://wa.me/${WHATSAPP_NUMBER}`;

function abrirWhatsApp(mensaje) {
    const texto = encodeURIComponent(
        mensaje || "Hola BizzSoft, quisiera información sobre sus soluciones."
    );
    window.open(`${WHATSAPP_BASE}?text=${texto}`, "_blank", "noopener,noreferrer");
}

// Los botones de sectores y demostraciones abren WhatsApp.
document.querySelectorAll("[data-pregunta]").forEach((elemento) => {
    elemento.addEventListener("click", () => abrirWhatsApp(elemento.dataset.pregunta));
});

// ------------------------------------------------------------
// Formulario de contacto: POST /api/lead/ (Django)
// ------------------------------------------------------------
const leadForm = document.getElementById("leadForm");
const leadEstado = document.getElementById("leadEstado");

function obtenerCookie(nombre) {
    const cookies = document.cookie ? document.cookie.split(";") : [];
    for (const cookie of cookies) {
        const item = cookie.trim();
        if (item.startsWith(`${nombre}=`)) {
            return decodeURIComponent(item.substring(nombre.length + 1));
        }
    }
    return "";
}

if (leadForm) {
    leadForm.addEventListener("submit", async (evento) => {
        evento.preventDefault();

        if (leadEstado) leadEstado.textContent = "Enviando...";
        const botonEnviar = leadForm.querySelector('[type="submit"]');
        if (botonEnviar) botonEnviar.disabled = true;

        const payload = Object.fromEntries(new FormData(leadForm).entries());

        try {
            const respuesta = await fetch("/api/lead/", {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": obtenerCookie("csrftoken")
                },
                body: JSON.stringify(payload)
            });

            let data = {};
            try {
                data = await respuesta.json();
            } catch (_) {
                data = {};
            }

            if (!respuesta.ok) {
                throw new Error(data.error || data.mensaje || "No se pudo enviar la solicitud. Inténtalo nuevamente.");
            }

            if (leadEstado) {
                leadEstado.textContent = data.mensaje || "Tu solicitud fue enviada correctamente.";
            }
            leadForm.reset();
        } catch (error) {
            if (leadEstado) {
                leadEstado.textContent = error.message || "Ocurrió un error al enviar el formulario.";
            }
        } finally {
            if (botonEnviar) botonEnviar.disabled = false;
        }
    });
}

// ------------------------------------------------------------
// Predictor demostrativo de ventas: tendencia lineal simple
// ------------------------------------------------------------
(() => {
    const abrir = document.getElementById("abrir-predictor");
    const modal = document.getElementById("predictor-modal");
    const cerrar = document.getElementById("predictor-cerrar");
    const calcular = document.getElementById("calcular-prediccion");
    const resultado = document.getElementById("predictor-resultado");
    const contacto = document.getElementById("predictor-contacto");

    if (!abrir || !modal) return;

    const abrirModal = () => {
        modal.hidden = false;
        document.body.style.overflow = "hidden";
        if (cerrar) cerrar.focus();
    };

    const cerrarModal = () => {
        modal.hidden = true;
        document.body.style.overflow = "";
        abrir.focus();
    };

    abrir.addEventListener("click", abrirModal);
    if (cerrar) cerrar.addEventListener("click", cerrarModal);

    modal.addEventListener("click", (evento) => {
        if (evento.target === modal) cerrarModal();
    });

    if (calcular && resultado) {
        calcular.addEventListener("click", () => {
            const valores = Array.from(modal.querySelectorAll(".venta-mes"))
                .map((campo) => Number(campo.value));

            if (valores.length !== 6 || valores.some((valor) => !Number.isFinite(valor) || valor <= 0)) {
                resultado.hidden = false;
                resultado.textContent = "Completa los 6 meses con valores mayores que cero.";
                return;
            }

            const n = valores.length;
            const promedioX = (n - 1) / 2;
            const promedioY = valores.reduce((suma, valor) => suma + valor, 0) / n;

            let numerador = 0;
            let denominador = 0;

            valores.forEach((valor, indice) => {
                numerador += (indice - promedioX) * (valor - promedioY);
                denominador += (indice - promedioX) ** 2;
            });

            const pendiente = denominador ? numerador / denominador : 0;
            const estimacion = Math.max(0, promedioY + pendiente * (n - promedioX));
            const ultimoMes = valores[n - 1];
            const variacion = ultimoMes ? ((estimacion - ultimoMes) / ultimoMes) * 100 : 0;

            resultado.hidden = false;
            resultado.replaceChildren();

            const etiqueta = document.createElement("span");
            etiqueta.textContent = "Estimación orientativa del próximo mes:";
            const salto1 = document.createElement("br");
            const cifra = document.createElement("strong");
            cifra.textContent = estimacion.toLocaleString("es-PE", { maximumFractionDigits: 2 });
            const salto2 = document.createElement("br");
            const tendencia = document.createElement("span");
            tendencia.textContent = `Tendencia frente al último mes: ${variacion >= 0 ? "+" : ""}${variacion.toFixed(1)}%.`;

            const nota = document.createElement("small");
            nota.textContent = " Demo basada únicamente en tendencia histórica; un proyecto real incorporaría variables relevantes y evaluación del modelo.";

            resultado.append(etiqueta, salto1, cifra, salto2, tendencia, nota);
        });
    }

    if (contacto) contacto.addEventListener("click", cerrarModal);

    document.addEventListener("keydown", (evento) => {
        if (evento.key === "Escape" && !modal.hidden) cerrarModal();
    });
})();

// ------------------------------------------------------------
// Filtros de tarjetas de proyectos
// ------------------------------------------------------------
(() => {
    const filtros = document.querySelectorAll(".biz-proyectos-filtros button");
    const tarjetas = document.querySelectorAll(".biz-proyectos-card");

    filtros.forEach((boton) => {
        boton.addEventListener("click", () => {
            const categoria = boton.dataset.filtro || "todos";

            filtros.forEach((filtro) => {
                const activo = filtro === boton;
                filtro.classList.toggle("filtro-activo", activo);
                filtro.setAttribute("aria-pressed", activo ? "true" : "false");
            });

            tarjetas.forEach((tarjeta) => {
                tarjeta.hidden = !(
                    categoria === "todos" ||
                    tarjeta.dataset.categoria === categoria
                );
            });
        });
    });
})();

// ------------------------------------------------------------
// Presentación automática de cada caso (3 escenas)
// ------------------------------------------------------------
(() => {
    const modal = document.getElementById("bizVideoModal");
    if (!modal) return;

    const imagen = document.getElementById("bizVideoImagen");
    const titulo = document.getElementById("bizVideoTitulo");
    const etapa = document.getElementById("bizVideoEtapa");
    const texto = document.getElementById("bizVideoTexto");
    const beneficio = document.getElementById("bizVideoBeneficio");
    const paso = document.getElementById("bizVideoPaso");
    const barra = document.getElementById("bizVideoBarra");

    const cerrar = document.getElementById("bizVideoCerrar");
    const anterior = document.getElementById("bizVideoAnterior");
    const siguiente = document.getElementById("bizVideoSiguiente");

    const nombresEtapas = ["El problema", "La solución", "Resultado esperado"];
    const DURACION_ESCENA = 10000;

    let escenas = [];
    let indice = 0;
    let temporizador = null;
    let tarjetaActiva = null;

    function mostrarEscena() {
        if (!escenas.length) return;

        if (etapa) etapa.textContent = nombresEtapas[indice];
        if (texto) texto.textContent = escenas[indice];
        if (paso) paso.textContent = `0${indice + 1} / 03`;
        if (barra) barra.style.width = `${((indice + 1) / 3) * 100}%`;

        if (anterior) anterior.disabled = indice === 0;
        if (siguiente) siguiente.disabled = indice === escenas.length - 1;
    }

    function detenerTemporizador() {
        if (temporizador !== null) {
            window.clearInterval(temporizador);
            temporizador = null;
        }
    }

    function iniciarTemporizador() {
        detenerTemporizador();
        temporizador = window.setInterval(() => {
            if (indice < escenas.length - 1) {
                indice += 1;
                mostrarEscena();
            } else {
                detenerTemporizador();
            }
        }, DURACION_ESCENA);
    }

    function abrirPresentacion(tarjeta) {
        const foto = tarjeta.querySelector(".biz-proyectos-video img");
        const nombre = tarjeta.querySelector(".biz-caso-detalle h3");
        const parrafos = tarjeta.querySelectorAll(".biz-caso-detalle p");

        if (!foto || !nombre || parrafos.length < 3) {
            console.error("No se encontraron los datos completos del caso BizzSoft.", tarjeta);
            return;
        }

        escenas = Array.from(parrafos).slice(0, 3).map((parrafo) =>
            parrafo.textContent
                .replace(/^(Problema|Solución|Resultado esperado):\s*/i, "")
                .trim()
        );

        if (imagen) {
            imagen.src = foto.currentSrc || foto.src;
            imagen.alt = foto.alt || nombre.textContent.trim();
        }
        if (titulo) titulo.textContent = nombre.textContent.trim();
        if (beneficio) beneficio.textContent = tarjeta.dataset.beneficio || "";

        tarjetaActiva = tarjeta;
        indice = 0;
        mostrarEscena();

        modal.hidden = false;
        document.body.style.overflow = "hidden";
        if (cerrar) cerrar.focus();

        iniciarTemporizador();
    }

    function cerrarPresentacion() {
        detenerTemporizador();
        modal.hidden = true;
        if (imagen) {
            imagen.removeAttribute("src");
            imagen.alt = "";
        }
        if (beneficio) beneficio.textContent = "";
        document.body.style.overflow = "";

        if (tarjetaActiva) {
            const boton = tarjetaActiva.querySelector(".biz-video-play");
            if (boton) boton.focus();
        }
        tarjetaActiva = null;
    }

    document.querySelectorAll(".biz-video-play").forEach((boton) => {
        boton.addEventListener("click", () => {
            const tarjeta = boton.closest(".biz-proyectos-card");
            if (tarjeta) abrirPresentacion(tarjeta);
        });
    });

    if (anterior) {
        anterior.addEventListener("click", () => {
            indice = Math.max(0, indice - 1);
            mostrarEscena();
            iniciarTemporizador();
        });
    }

    if (siguiente) {
        siguiente.addEventListener("click", () => {
            indice = Math.min(escenas.length - 1, indice + 1);
            mostrarEscena();
            iniciarTemporizador();
        });
    }

    if (cerrar) cerrar.addEventListener("click", cerrarPresentacion);

    modal.addEventListener("click", (evento) => {
        if (evento.target === modal) cerrarPresentacion();
    });

    document.addEventListener("keydown", (evento) => {
        if (evento.key === "Escape" && !modal.hidden) cerrarPresentacion();
        if (!modal.hidden && evento.key === "ArrowLeft" && anterior) anterior.click();
        if (!modal.hidden && evento.key === "ArrowRight" && siguiente) siguiente.click();
    });
})();

