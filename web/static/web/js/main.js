// BizzSoft: la web presenta los servicios; la atención conversacional ocurre en WhatsApp.
const WHATSAPP_NUMBER = "51978778434";
const WHATSAPP_BASE = `https://wa.me/${WHATSAPP_NUMBER}`;

function abrirWhatsApp(mensaje) {
    const texto = encodeURIComponent(mensaje || "Hola BizzSoft, quisiera información sobre sus soluciones.");
    window.open(`${WHATSAPP_BASE}?text=${texto}`, "_blank", "noopener,noreferrer");
}

// Los botones de sectores y demostraciones llevan la consulta directamente al único asistente: WhatsApp.
document.querySelectorAll("[data-pregunta]").forEach((elemento) => {
    elemento.addEventListener("click", () => abrirWhatsApp(elemento.dataset.pregunta));
});

// El formulario tradicional sigue disponible como alternativa de contacto.
const leadForm = document.getElementById("leadForm");
const leadEstado = document.getElementById("leadEstado");

function obtenerCookie(nombre) {
    const cookies = document.cookie ? document.cookie.split(";") : [];
    for (const cookie of cookies) {
        const item = cookie.trim();
        if (item.startsWith(nombre + "=")) return decodeURIComponent(item.substring(nombre.length + 1));
    }
    return "";
}

if (leadForm) {
    leadForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        leadEstado.textContent = "Enviando...";
        const payload = Object.fromEntries(new FormData(leadForm).entries());
        try {
            const respuesta = await fetch("/api/lead/", {
                method: "POST",
                credentials: "same-origin",
                headers: { "Content-Type": "application/json", "X-CSRFToken": obtenerCookie("csrftoken") },
                body: JSON.stringify(payload)
            });
            const data = await respuesta.json();
            if (!respuesta.ok) throw new Error(data.error || "No se pudo enviar.");
            leadEstado.textContent = data.mensaje;
            leadForm.reset();
        } catch (error) {
            leadEstado.textContent = error.message;
        }
    });
}

// BizSoft v9: demo local de predictor de ventas (tendencia lineal)
(() => {
 const abrir=document.getElementById('abrir-predictor'), modal=document.getElementById('predictor-modal');
 const cerrar=document.getElementById('predictor-cerrar'), calcular=document.getElementById('calcular-prediccion');
 const resultado=document.getElementById('predictor-resultado'), contacto=document.getElementById('predictor-contacto');
 if(!abrir||!modal) return;


     const close=()=>{modal.hidden=true;document.body.style.overflow=''};
 abrir.addEventListener('click',()=>{modal.hidden=false;document.body.style.overflow='hidden'});
 cerrar.addEventListener('click',close); modal.addEventListener('click',e=>{if(e.target===modal) close()});
 calcular.addEventListener('click',()=>{
   const y=[...modal.querySelectorAll('.venta-mes')].map(i=>Number(i.value));
   if(y.some(v=>!Number.isFinite(v)||v<=0)){resultado.hidden=false;resultado.textContent='Completa los 6 meses con valores mayores que cero.';return;}
   const n=y.length, xm=(n-1)/2, ym=y.reduce((a,b)=>a+b,0)/n;
   let num=0,den=0; y.forEach((v,i)=>{num+=(i-xm)*(v-ym);den+=(i-xm)**2});
   const slope=num/den, pred=Math.max(0,ym+slope*((n)-xm));
   const pct=ym?((pred-y[n-1])/y[n-1])*100:0;
   resultado.hidden=false;
   resultado.innerHTML=`Estimación orientativa del próximo mes:<br><strong>${pred.toLocaleString('es-PE',{maximumFractionDigits:2})}</strong><br>Tendencia frente al último mes: ${pct>=0?'+':''}${pct.toFixed(1)}%. <small>Demo basada únicamente en tendencia histórica; un proyecto real incorporaría variables relevantes y evaluación del modelo.</small>`;
 });
 contacto.addEventListener('click',close);
})();


// BizzSoft: filtros de miniaturas estáticas de proyectos.
(() => {
    const filtros = document.querySelectorAll(".biz-proyectos-filtros button");
    const tarjetas = document.querySelectorAll(".biz-proyectos-card");
    filtros.forEach((boton) => {
        boton.addEventListener("click", () => {
            const categoria = boton.dataset.filtro;
            filtros.forEach((f) => {
                const activo = f === boton;
                f.classList.toggle("filtro-activo", activo);
                f.setAttribute("aria-pressed", activo ? "true" : "false");
            });
            tarjetas.forEach((tarjeta) => {
                tarjeta.hidden = !(categoria === "todos" || tarjeta.dataset.categoria === categoria);
            });
        });
    });
})();
/* ======================================
   BIZSSOFT - PRESENTACIÓN AUTOMÁTICA
   DE CASOS
   ====================================== */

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

    const nombresEtapas = [
        "El problema",
        "La solución",
        "Resultado esperado"
    ];

    let escenas = [];
    let indice = 0;
    let temporizador = null;

    function mostrarEscena() {
        etapa.textContent = nombresEtapas[indice];
        texto.textContent = escenas[indice];

        paso.textContent = `0${indice + 1} / 03`;

        barra.style.width =
            `${((indice + 1) / 3) * 100}%`;
    }

    function iniciarTemporizador() {
        clearInterval(temporizador);

        temporizador = setInterval(() => {
            if (indice < 2) {
                indice++;
                mostrarEscena();
            } else {
                clearInterval(temporizador);
            }
        }, 10000);
    }

    function abrirPresentacion(tarjeta) {
        const foto = tarjeta.querySelector(
            ".biz-proyectos-video img"
        );

        const nombre = tarjeta.querySelector(
            ".biz-caso-detalle h3"
        );

        const parrafos = tarjeta.querySelectorAll(
            ".biz-caso-detalle p"
        );

        if (!foto || !nombre || parrafos.length < 3) {
            console.error(
                "No se encontraron los datos del caso BizzSoft."
            );
            return;
        }

        imagen.src = foto.src;
        imagen.alt = foto.alt;

        titulo.textContent = nombre.textContent;
        if (beneficio) {
            beneficio.textContent = tarjeta.dataset.beneficio || "";
        }

        escenas = Array.from(parrafos)
            .slice(0, 3)
            .map(parrafo => {
                return parrafo.textContent
                    .replace(
                        /^(Problema|Solución|Resultado esperado):\s*/i,
                        ""
                    )
                    .trim();
            });

        indice = 0;

        mostrarEscena();

        modal.hidden = false;
        document.body.style.overflow = "hidden";

        iniciarTemporizador();
    }

    function cerrarPresentacion() {
        clearInterval(temporizador);

        modal.hidden = true;

        imagen.src = "";
        if (beneficio) beneficio.textContent = "";

        document.body.style.overflow = "";
    }

    document.querySelectorAll(".biz-video-play")
        .forEach(boton => {
            boton.addEventListener("click", () => {
                const tarjeta = boton.closest(
                    ".biz-proyectos-card"
                );

                if (tarjeta) {
                    abrirPresentacion(tarjeta);
                }
            });
        });

    anterior.addEventListener("click", () => {
        indice = Math.max(0, indice - 1);

        mostrarEscena();
        iniciarTemporizador();
    });

    siguiente.addEventListener("click", () => {
        indice = Math.min(2, indice + 1);

        mostrarEscena();
        iniciarTemporizador();
    });

    cerrar.addEventListener("click", cerrarPresentacion);

    modal.addEventListener("click", evento => {
        if (evento.target === modal) {
            cerrarPresentacion();
        }
    });

    document.addEventListener("keydown", evento => {
        if (
            evento.key === "Escape" &&
            !modal.hidden
        ) {
            cerrarPresentacion();
        }
    });
})();
