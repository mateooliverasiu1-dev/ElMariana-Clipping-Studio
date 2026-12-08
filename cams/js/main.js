/* ==========================================================
   C.A.M.S — interfaz del sitio
   ========================================================== */
{
  const D = window.CAMS_DATA || { manufactureras: [], plazasLibres: 0, email: "mateooliverasiu1@gmail.com" };
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (v) => String(v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- divisiones + fichas del hangar ---------- */
  const ICON = {
    planeador: '<path d="M24 6c1.6 0 2.2 2 2.2 5v29l4 2v2l-6.2-1.2L17.8 44v-2l4-2V11c0-3 .6-5 2.2-5z"/><path d="M4 19.5l17.8-1.3M44 19.5l-17.8-1.3"/><path class="cu" d="M4 19.5v2.5M44 19.5v2.5"/>',
    avion: '<path d="M24 3l3.2 9v8.5L42 33v4l-14.8-4.6V38l5 3.6V44L24 42l-8.2 2v-2.4l5-3.6v-5.6L6 37v-4l14.8-12.5V12z"/><path class="cu" d="M21.5 13.5h5"/>',
    dron: '<rect x="19" y="19" width="10" height="10" rx="1.5"/><path d="M20 20l-6-6M28 20l6-6M20 28l-6 6M28 28l6 6"/><circle cx="12" cy="12" r="7"/><circle cx="36" cy="12" r="7"/><circle cx="12" cy="36" r="7"/><circle cx="36" cy="36" r="7"/><path class="cu" d="M8 12h8M32 12h8M8 36h8M32 36h8"/>',
    carro: '<path d="M4 31v-6l7-2.5 6-7h13l7 7 7 2v6.5"/><path d="M18.5 31h11M4 31h3.5M40.5 31H44"/><circle cx="13" cy="31" r="5"/><circle cx="35" cy="31" r="5"/><path class="cu" d="M18 22.5h19"/><path d="M38 15.5h6v3"/>',
    misil: '<path d="M24 3c5 4.5 6.5 11 6.5 17v14h-13V20c0-6 1.5-12.5 6.5-17z"/><path d="M17.5 28L11 35.5V41l6.5-3.5M30.5 28l6.5 7.5V41l-6.5-3.5"/><path class="cu" d="M17.5 14.5h13M21 38l3 6 3-6"/>',
    etc: '<rect x="7" y="7" width="34" height="34" stroke-dasharray="4 3.2"/><path class="cu" d="M24 15v18M15 24h18"/>'
  };

  const MODELS = [
    {
      key: "planeador", tab: "Planeador", div: "Planeadores",
      card: "Vuelo sin motor: aerodinámica pura, lanzamiento a mano o con liga.",
      code: "CAMS-PL / modelo de referencia", name: "Planeador de ala alta",
      desc: "La mejor escuela del comité: si un planeador vuela bien, cualquier avión puede volar bien. Ala larga con diedro y cola en T.",
      spec: [["Envergadura", "1.2 m"], ["Peso objetivo", "300–400 g"], ["Propulsión", "Sin motor, lanzamiento a mano"], ["Control", "Libre o 2 canales"], ["Material", "Balsa y espuma depron"], ["Nivel", "Inicial"]]
    },
    {
      key: "avion", tab: "Avión RC", div: "Aviones RC",
      card: "Ala fija con motor eléctrico, desde entrenadores hasta cazas a escala.",
      code: "CAMS-AV / modelo de referencia", name: "Caza de ala delta",
      desc: "Ala delta con canards y doble deriva. Rápido, estable a alta velocidad y el favorito de WarHawk Industries.",
      spec: [["Envergadura", "0.9 m"], ["Peso objetivo", "600–700 g"], ["Propulsión", "EDF 64 mm o hélice brushless"], ["Control", "4 canales"], ["Material", "Espuma EPO y fibra de carbono"], ["Nivel", "Intermedio"]]
    },
    {
      key: "dron", tab: "Dron", div: "Drones",
      card: "Multirrotores para video, carreras y pruebas de estabilidad.",
      code: "CAMS-DR / modelo de referencia", name: "Cuadricóptero de 250 mm",
      desc: "Cuatro motores, controladora de vuelo y cámara al frente. Las hélices protegidas permiten practicar sin miedo.",
      spec: [["Diagonal", "250 mm"], ["Peso objetivo", "400–500 g"], ["Propulsión", "4 motores brushless 2205"], ["Control", "Controladora Betaflight o INAV"], ["Material", "Marco de fibra de carbono"], ["Nivel", "Intermedio"]]
    },
    {
      key: "carro", tab: "Carro RC", div: "Carros RC",
      card: "Vehículos terrestres para probar motores, baterías y electrónica.",
      code: "CAMS-CR / modelo de referencia", name: "Carro de pista 1:10",
      desc: "Banco de pruebas en tierra: aquí se prueban motores, variadores y baterías antes de subirlos a un avión.",
      spec: [["Escala", "1:10"], ["Peso objetivo", "1.5–1.8 kg"], ["Propulsión", "Motor brushless 3650"], ["Control", "2 canales"], ["Material", "Chasis de aluminio, carrocería de policarbonato"], ["Nivel", "Inicial"]]
    },
    {
      key: "misil", tab: "Misil RC", div: "Misiles RC",
      card: "Cohetes de modelismo con aletas, paracaídas y motores certificados.",
      code: "CAMS-MS / modelo de referencia", name: "Cohete de cuatro aletas",
      desc: "Cohete de modelismo con estabilización por aletas y recuperación en paracaídas. Siempre bajo el protocolo de seguridad.",
      spec: [["Longitud", "60 cm"], ["Peso objetivo", "150–200 g"], ["Propulsión", "Motor comercial certificado A–C"], ["Recuperación", "Paracaídas"], ["Material", "Tubo de cartón, aletas de balsa"], ["Nivel", "Avanzado, con adulto"]]
    }
  ];

  $("#divGrid").innerHTML = MODELS.map((m) => `
    <button class="div-card" type="button" data-model="${m.key}">
      <svg viewBox="0 0 48 48" aria-hidden="true">${ICON[m.key]}</svg>
      <span><span class="dc-t">${m.div}</span><span class="dc-p">${m.card}</span><span class="go">Ver en 3D →</span></span>
    </button>`).join("") + `
    <div class="div-card etc">
      <svg viewBox="0 0 48 48" aria-hidden="true">${ICON.etc}</svg>
      <span><span class="dc-t">Lo que sigue</span><span class="dc-p">Hidroaviones, autogiros, rovers… si se puede diseñar y construir, cabe en el comité.</span></span>
    </div>`;

  $("#tabs").innerHTML = MODELS.map((m, i) =>
    `<button class="tab" role="tab" type="button" id="tab-${m.key}" data-model="${m.key}" aria-selected="${i === 1}">${m.tab}</button>`).join("");

  /* ---------- 3D ---------- */
  let hangar = null;
  const has3D = !!(window.CAMS3D && window.THREE);
  if (has3D) {
    try { window.CAMS3D.createHero($("#heroCanvas")); } catch (e) { console.warn(e); }
    try { hangar = window.CAMS3D.createHangar($("#hangarCanvas")); } catch (e) { console.warn(e); }
  }
  if (!hangar) document.querySelector(".hangar-box").classList.add("no-gl");

  function select(key, scroll) {
    const m = MODELS.find((x) => x.key === key);
    if (!m) return;
    document.querySelectorAll(".tab").forEach((t) => t.setAttribute("aria-selected", String(t.dataset.model === key)));
    $("#specCode").textContent = m.code;
    $("#specName").textContent = m.name;
    $("#specDesc").textContent = m.desc;
    $("#specList").innerHTML = m.spec.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
    if (hangar) { hangar.setModel(key); hangar.nudge(0.06); }
    if (scroll) $("#hangar").scrollIntoView({ behavior: REDUCED ? "auto" : "smooth" });
  }
  $("#tabs").addEventListener("click", (e) => { const b = e.target.closest(".tab"); if (b) select(b.dataset.model); });
  $("#tabs").addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const tabs = [...document.querySelectorAll(".tab")];
    let i = tabs.indexOf(document.activeElement);
    if (i < 0) return;
    i = (i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length;
    tabs[i].focus();
    select(tabs[i].dataset.model);
  });
  $("#divGrid").addEventListener("click", (e) => { const b = e.target.closest("[data-model]"); if (b) select(b.dataset.model, true); });
  select("avion");

  /* ---------- HUD del hero ---------- */
  const hud = { alt: 120, vel: 42, hdg: 270 };
  const hAlt = $("#hAlt"), hVel = $("#hVel"), hHdg = $("#hHdg"), hHor = $("#hHor");
  let ht = 0;
  function hudTick() {
    ht += 0.05;
    hud.alt = 120 + Math.sin(ht * 0.8) * 9 + Math.sin(ht * 2.1) * 2;
    hud.vel = 42 + Math.sin(ht * 0.5) * 4;
    hud.hdg = (270 + Math.sin(ht * 0.3) * 6 + 360) % 360;
    hAlt.textContent = String(Math.round(hud.alt)).padStart(4, "0");
    hVel.textContent = String(Math.round(hud.vel)).padStart(3, "0");
    hHdg.textContent = String(Math.round(hud.hdg)).padStart(3, "0");
    const roll = Math.sin(ht * 0.55) * 0.32 + Math.sin(ht * 0.21) * 0.12;
    hHor.style.transform = `rotate(${(-roll * 40).toFixed(2)}deg)`;
  }
  if (!REDUCED) setInterval(hudTick, 100);

  /* ---------- registro de manufactureras ---------- */
  const flag = '<span class="flag" aria-hidden="true"><i></i><i></i><i></i></span>';
  $("#registro").innerHTML = D.manufactureras.map((m) => `
    <article class="dossier" aria-labelledby="mf-${esc(m.id)}">
      <div class="dossier-id">
        <span class="stamp">Expediente ${esc(m.id)} · ${esc(m.alta)}</span>
        <img class="dossier-logo" src="${esc(m.logo)}" alt="Logotipo de ${esc(m.nombre)}" width="980" height="285">
        <p class="slogan">${esc(m.slogan)}</p>
        <dl class="facts">
          <div><dt>Registro</dt><dd>${esc(m.id)}</dd></div>
          <div><dt>País</dt><dd>${esc(m.pais)}</dd></div>
          <div><dt>Fundadores</dt><dd>${m.fundadores.length}</dd></div>
          <div><dt>Estatus</dt><dd>Activa</dd></div>
        </dl>
      </div>
      <div class="dossier-body">
        <h3 id="mf-${esc(m.id)}">${esc(m.nombre)}</h3>
        <p>${esc(m.descripcion)}</p>
        <ul class="tags">${m.especialidad.map((s) => `<li>${esc(s)}</li>`).join("")}</ul>
        <p class="founders-title">Fundadores</p>
        <div class="badges">
          ${m.fundadores.map((f) => `
          <figure class="badge" tabindex="0" style="margin:0">
            <div class="badge-top"><span>${esc(m.id)}</span><img src="${esc(m.emblema)}" alt="" width="44" height="16" style="width:44px;height:auto"></div>
            <div class="photo">
              <img src="${esc(f.foto)}" alt="Foto de ${esc(f.nombre)}" loading="lazy" style="object-position:${esc(f.posicion || "50% 35%")}">
              <span class="scan"></span>
            </div>
            <figcaption class="badge-info">
              <h4>${esc(f.nombre)}</h4>
              <p>${esc(f.rol)} · ${/mex/i.test(f.nacionalidad) ? flag : ""}${esc(f.nacionalidad)}</p>
            </figcaption>
          </figure>`).join("")}
        </div>
      </div>
    </article>`).join("");

  const total = D.manufactureras.length;
  $("#slots").innerHTML = Array.from({ length: D.plazasLibres || 0 }, (_, i) => `
    <a class="slot" href="#ingreso">
      <span><code>Registro ${String(total + i + 1).padStart(3, "0")}</code><b>Plaza disponible</b>Tu manufacturera puede ser la siguiente.</span>
      <span class="plus" aria-hidden="true">+</span>
    </a>`).join("");
  $("#statM").textContent = total;
  $("#statF").textContent = D.manufactureras.reduce((n, m) => n + m.fundadores.length, 0);

  // Tarjetas con inclinación 3D
  if (!REDUCED && matchMedia("(hover: hover)").matches) {
    document.querySelectorAll(".badge").forEach((b) => {
      b.addEventListener("pointermove", (e) => {
        const r = b.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        b.style.setProperty("--ry", `${(x * 14).toFixed(2)}deg`);
        b.style.setProperty("--rx", `${(-y * 14).toFixed(2)}deg`);
        b.style.setProperty("--gx", `${(100 - (x + 0.5) * 100).toFixed(1)}%`);
      });
      b.addEventListener("pointerleave", () => { b.style.setProperty("--rx", "0deg"); b.style.setProperty("--ry", "0deg"); });
    });
  }

  /* ---------- generador de solicitud ---------- */
  const F = {
    nombre: $("#fNombre"), slogan: $("#fSlogan"), equipo: $("#fEquipo"), tipo: $("#fTipo"),
    proyecto: $("#fProyecto"), desc: $("#fDesc"), seg: $("#fSeg"), aLogo: $("#aLogo"), aFotos: $("#aFotos"), aProy: $("#aProy")
  };
  const KEY = "cams-solicitud";
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || "{}");
    Object.keys(F).forEach((k) => { if (k in saved) { if (F[k].type === "checkbox") F[k].checked = !!saved[k]; else F[k].value = saved[k]; } });
  } catch (e) { /* sin almacenamiento */ }

  let subject = "", body = "";
  function build() {
    const v = (el) => el.value.trim();
    const nombre = v(F.nombre) || "[Nombre de la manufacturera]";
    const equipo = v(F.equipo).split("\n").map((s) => s.trim()).filter(Boolean);
    subject = `Solicitud de ingreso — ${v(F.nombre) || "Nueva manufacturera"}`;
    const adj = [F.aLogo.checked && "Logo", F.aFotos.checked && "Fotos del equipo", F.aProy.checked && "Foto o boceto del proyecto"].filter(Boolean);
    body = [
      "Comité de Aero Manufactureras Scrompi (C.A.M.S)",
      "Solicitud de ingreso",
      "",
      `MANUFACTURERA: ${nombre}`,
      `SLOGAN: ${v(F.slogan) || "[Slogan]"}`,
      "",
      "EQUIPO:",
      ...(equipo.length ? equipo.map((s) => `  - ${s}`) : ["  - [Nombre completo — rol]"]),
      "",
      "PROYECTO 1:",
      `  Nombre: ${v(F.proyecto) || "[Nombre del proyecto]"}`,
      `  Tipo: ${F.tipo.value}`,
      `  Descripción: ${v(F.desc) || "[Qué es, de qué está hecho y en qué etapa va]"}`,
      "",
      `ADJUNTOS: ${adj.length ? adj.join(", ") : "[Logo, fotos del equipo, foto del proyecto]"}`,
      "",
      F.seg.checked ? "Aceptamos el protocolo de seguridad del comité." : "[Pendiente: aceptar el protocolo de seguridad]",
      "",
      "Gracias,",
      equipo.length ? equipo[0].split(/[—-]/)[0].trim() : "[Tu nombre]"
    ].join("\n");
    $("#outSubject").textContent = subject;
    $("#outBody").textContent = body;
    $("#mailBtn").href = `mailto:${D.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;

    const checks = [v(F.nombre), v(F.slogan), equipo.length, v(F.proyecto) && v(F.desc), F.aLogo.checked, F.aFotos.checked, F.aProy.checked, F.seg.checked];
    const ok = checks.filter(Boolean).length;
    $("#meterBar").style.width = `${(ok / checks.length) * 100}%`;
    $("#meterTxt").textContent = ok === checks.length ? "Expediente completo: listo para enviar." : `Expediente: ${ok} de ${checks.length} requisitos.`;

    try {
      const s = {};
      Object.keys(F).forEach((k) => { s[k] = F[k].type === "checkbox" ? F[k].checked : F[k].value; });
      localStorage.setItem(KEY, JSON.stringify(s));
    } catch (e) { /* sin almacenamiento */ }
  }
  $("#genForm").addEventListener("input", build);
  $("#genForm").addEventListener("change", build);
  $("#genForm").addEventListener("submit", (e) => e.preventDefault());
  build();

  const msg = $("#copyMsg");
  async function copy(text, ok) {
    try {
      await navigator.clipboard.writeText(text);
      msg.textContent = ok;
    } catch (e) {
      const ta = document.createElement("textarea");
      ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      let done = false;
      try { done = document.execCommand("copy"); } catch (err) { done = false; }
      ta.remove();
      msg.textContent = done ? ok : `No se pudo copiar automáticamente. Correo: ${D.email}`;
    }
    clearTimeout(copy.t);
    copy.t = setTimeout(() => { msg.textContent = ""; }, 4000);
  }
  $("#copyBody").addEventListener("click", () => copy(`Para: ${D.email}\nAsunto: ${subject}\n\n${body}`, "Solicitud copiada. Pégala en tu correo y adjunta las imágenes."));
  $("#copyMail").addEventListener("click", () => copy(D.email, `Correo copiado: ${D.email}`));

  /* ---------- navegación ---------- */
  const menu = $("#menu"), mb = $("#menuBtn");
  mb.addEventListener("click", () => {
    const open = mb.getAttribute("aria-expanded") !== "true";
    mb.setAttribute("aria-expanded", String(open));
    menu.classList.toggle("open", open);
  });
  menu.addEventListener("click", (e) => {
    if (e.target.closest("a")) { mb.setAttribute("aria-expanded", "false"); menu.classList.remove("open"); }
  });
  const links = [...menu.querySelectorAll("a:not(.btn)")];
  const navIO = new IntersectionObserver((en) => {
    en.forEach((x) => {
      if (x.isIntersecting) links.forEach((a) => a.classList.toggle("on", a.getAttribute("href") === `#${x.target.id}`));
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  ["mision", "divisiones", "hangar", "integrantes", "ingreso"].forEach((id) => navIO.observe(document.getElementById(id)));

  $("#year").textContent = new Date().getFullYear();
}
