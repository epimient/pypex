// Web de PyPex: menú lanzador, campo de píxeles, terminal que escribe y detalles.
(() => {
  "use strict";
  const raiz = document.body.dataset.raiz || "";
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (sel, el = document) => el.querySelector(sel);
  const $$ = (sel, el = document) => [...el.querySelectorAll(sel)];

  // ---- Espacio actual en la barra -------------------------------------------
  const grupo = $("main")?.dataset.grupo;
  $$(".barra-espacios a").forEach((a) => {
    if (a.dataset.espacio === grupo) a.setAttribute("aria-current", "page");
  });

  // ---- Copiar ---------------------------------------------------------------
  async function copiar(texto, boton) {
    try {
      await navigator.clipboard.writeText(texto);
      const antes = boton.textContent;
      boton.textContent = "Copiado";
      boton.classList.add("hecho");
      setTimeout(() => { boton.textContent = antes; boton.classList.remove("hecho"); }, 1400);
    } catch { boton.textContent = "Selecciona y copia"; }
  }
  $$("[data-copiar]").forEach((b) => b.addEventListener("click", () => copiar(b.dataset.copiar, b)));
  $$("pre.codigo").forEach((pre) => {
    const caja = document.createElement("div");
    caja.className = "bloque";
    pre.replaceWith(caja);
    caja.append(pre);
    const boton = document.createElement("button");
    boton.type = "button";
    boton.className = "copiar";
    boton.textContent = "Copiar";
    boton.setAttribute("aria-label", "Copiar el código");
    boton.addEventListener("click", () => copiar(pre.innerText.replace(/\n$/, ""), boton));
    caja.append(boton);
  });

  // ---- Lanzador -------------------------------------------------------------
  const lanzador = $("#lanzador");
  const entrada = $("input", lanzador);
  const lista = $("#lanzador-lista");
  const ruta = $(".lanzador-ruta", lanzador);
  let datos = null;
  let pila = [];        // niveles abiertos: [{titulo, opciones}]
  let opciones = [];    // lo que se ve ahora
  let elegida = 0;
  let antesDeAbrir = null;

  const sinTildes = (t) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const ir = (url) => { location.href = /^https?:/.test(url) ? url : raiz + url; };

  async function cargar() {
    if (datos) return datos;
    const r = await fetch(raiz + "indice.json");
    datos = await r.json();
    return datos;
  }

  function nivelRaiz() {
    const glifos = { Empieza: "1", Aprende: "2", Referencia: "3", Publica: "4", Proyecto: "5" };
    const grupos = datos.grupos.map((g) => ({
      glifo: glifos[g.nombre] || g.nombre[0], titulo: g.nombre,
      detalle: g.paginas.map((p) => p.t).join(" · "), tipo: "›",
      abrir: () => entrarEn(g.nombre, g.paginas.map((p) => paginaComoOpcion(p))),
    }));
    const acciones = [
      { glifo: "~", titulo: "Inicio", detalle: "La portada de PyPex", tipo: "ir", abrir: () => ir("") },
      { glifo: "$", titulo: "Copiar «pip install pypex-engine»", detalle: "Instala PyPex desde PyPI", tipo: "copiar",
        abrir: () => { navigator.clipboard?.writeText("pip install pypex-engine"); cerrar(); } },
      { glifo: "G", titulo: "Código en GitHub", detalle: "github.com/epimient/pypex", tipo: "web", abrir: () => ir("https://github.com/epimient/pypex") },
      { glifo: "P", titulo: "Paquete en PyPI", detalle: "pypi.org/project/pypex-engine", tipo: "web", abrir: () => ir("https://pypi.org/project/pypex-engine/") },
    ];
    return [{ cabecera: "Documentación" }, ...grupos, { cabecera: "Acciones" }, ...acciones];
  }

  function paginaComoOpcion(p) {
    const secciones = datos.indice.filter((e) => e.u.startsWith(p.u + "#") && e.n === 2);
    return {
      glifo: "#", titulo: p.t, detalle: (datos.indice.find((e) => e.u === p.u) || {}).x || "",
      tipo: secciones.length ? "›" : "ir",
      abrir: () => ir(p.u),
      entrar: secciones.length
        ? () => entrarEn(p.t, [{ glifo: "⏎", titulo: "Abrir la página", detalle: p.t, tipo: "ir", abrir: () => ir(p.u) },
            ...secciones.map((s) => ({ glifo: "§", titulo: s.t, detalle: p.t, tipo: "ir", abrir: () => ir(s.u) }))])
        : null,
    };
  }

  function entrarEn(titulo, nuevas) {
    pila.push({ titulo, opciones: nuevas });
    entrada.value = "";
    pintar(nuevas, "avanza");
  }

  function volver() {
    if (pila.length <= 1) return false;
    pila.pop();
    pintar(pila[pila.length - 1].opciones, "retrocede");
    return true;
  }

  function buscar(texto) {
    const palabras = sinTildes(texto).split(/\s+/).filter(Boolean);
    const encontrados = [];
    for (const e of datos.indice) {
      const titulo = sinTildes(e.t);
      const todo = titulo + " " + sinTildes(e.g) + " " + sinTildes(e.x || "");
      if (!palabras.every((p) => todo.includes(p))) continue;
      let puntos = palabras.every((p) => titulo.includes(p)) ? 2 : 0;
      if (titulo.startsWith(palabras[0])) puntos += 2;
      if (!e.n) puntos += 1;
      if (e.n === 3) puntos -= 0.5;
      encontrados.push({ e, puntos });
    }
    encontrados.sort((a, b) => b.puntos - a.puntos);
    return encontrados.slice(0, 40).map(({ e }) => ({
      glifo: e.n ? "§" : "#", titulo: e.t, detalle: e.n ? e.g : e.g + (e.x ? " · " + e.x : ""),
      tipo: "ir", marcar: palabras, abrir: () => ir(e.u),
    }));
  }

  function resaltar(texto, palabras) {
    const seguro = texto.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    if (!palabras?.length) return seguro;
    const base = sinTildes(seguro);
    const marcas = new Array(seguro.length).fill(false);
    for (const p of palabras) {
      let i = base.indexOf(p);
      while (i !== -1 && p) { for (let k = i; k < i + p.length; k++) marcas[k] = true; i = base.indexOf(p, i + p.length); }
    }
    let html = "", dentro = false;
    for (let i = 0; i < seguro.length; i++) {
      if (marcas[i] !== dentro) { html += marcas[i] ? "<mark>" : "</mark>"; dentro = marcas[i]; }
      html += seguro[i];
    }
    return dentro ? html + "</mark>" : html;
  }

  function pintar(nuevas, movimiento) {
    opciones = nuevas.filter((o) => !o.cabecera);
    elegida = 0;
    ruta.textContent = ["PyPex", ...pila.slice(1).map((n) => n.titulo)].join("  ›  ");
    lista.replaceChildren();
    lista.classList.remove("avanza", "retrocede");
    if (movimiento && !quieto) { void lista.offsetWidth; lista.classList.add(movimiento); }
    if (!opciones.length) {
      const li = document.createElement("li");
      li.className = "vacio";
      li.textContent = "Nada encontrado. Prueba con otra palabra, como «sprite», «sonido» o «export».";
      lista.append(li);
      entrada.setAttribute("aria-activedescendant", "");
      return;
    }
    let n = 0;
    for (const o of nuevas) {
      const li = document.createElement("li");
      if (o.cabecera) {
        li.className = "titulo-grupo";
        li.setAttribute("role", "presentation");
        li.textContent = o.cabecera;
      } else {
        const indice = n++;
        li.id = "opcion-" + indice;
        li.setAttribute("role", "option");
        li.innerHTML = `<span class="glifo" aria-hidden="true"></span><span class="texto"><b>${resaltar(o.titulo, o.marcar)}</b><small>${resaltar(o.detalle || "", o.marcar)}</small></span><span class="tipo" aria-hidden="true"></span>`;
        $(".glifo", li).textContent = o.glifo;
        $(".tipo", li).textContent = o.tipo;
        li.addEventListener("mousemove", () => { if (elegida !== indice) elegir(indice, false); });
        li.addEventListener("click", () => activar(indice));
      }
      lista.append(li);
    }
    elegir(0, true);
  }

  function elegir(i, desplazar = true) {
    if (!opciones.length) return;
    elegida = (i + opciones.length) % opciones.length;
    $$("li[role=option]", lista).forEach((li, k) => li.setAttribute("aria-selected", String(k === elegida)));
    const li = $("#opcion-" + elegida, lista);
    entrada.setAttribute("aria-activedescendant", li.id);
    if (desplazar) li.scrollIntoView({ block: "nearest" });
  }

  function activar(i = elegida, profundizar = false) {
    const o = opciones[i];
    if (!o) return;
    if (profundizar && o.entrar) return o.entrar();
    if (o.entrar && !profundizar && o.tipo === "›" && !entrada.value) return o.entrar();
    o.abrir();
  }

  async function abrir() {
    if (!lanzador.hidden) return;
    antesDeAbrir = document.activeElement;
    lanzador.hidden = false;
    lanzador.classList.remove("cerrando");
    $$("[data-abrir-menu]").forEach((b) => b.setAttribute("aria-expanded", "true"));
    document.documentElement.style.overflow = "hidden";
    entrada.value = "";
    entrada.focus();
    try {
      await cargar();
      pila = [{ titulo: "PyPex", opciones: nivelRaiz() }];
      pintar(pila[0].opciones);
    } catch {
      lista.innerHTML = '<li class="vacio">No se pudo cargar el índice. Abre la web desde un servidor (python -m http.server).</li>';
    }
  }

  function cerrar() {
    if (lanzador.hidden) return;
    $$("[data-abrir-menu]").forEach((b) => b.setAttribute("aria-expanded", "false"));
    document.documentElement.style.overflow = "";
    const fin = () => { lanzador.hidden = true; lanzador.classList.remove("cerrando"); };
    if (quieto) fin(); else { lanzador.classList.add("cerrando"); setTimeout(fin, 140); }
    antesDeAbrir?.focus?.();
  }

  $$("[data-abrir-menu]").forEach((b) => b.addEventListener("click", abrir));
  $$("[data-cerrar-menu]").forEach((b) => b.addEventListener("click", cerrar));

  entrada.addEventListener("input", () => {
    if (!datos) return;
    const texto = entrada.value.trim();
    if (texto) pintar(buscar(texto));
    else pintar(pila[pila.length - 1].opciones);
  });

  entrada.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") { e.preventDefault(); elegir(elegida + 1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); elegir(elegida - 1); }
    else if (e.key === "Home" && !entrada.value) { e.preventDefault(); elegir(0); }
    else if (e.key === "End" && !entrada.value) { e.preventDefault(); elegir(opciones.length - 1); }
    else if (e.key === "Enter") { e.preventDefault(); activar(); }
    else if (e.key === "ArrowRight" && !entrada.value) { e.preventDefault(); activar(elegida, true); }
    else if ((e.key === "ArrowLeft" || e.key === "Backspace") && !entrada.value) { if (volver()) e.preventDefault(); }
    else if (e.key === "Tab") { e.preventDefault(); elegir(elegida + (e.shiftKey ? -1 : 1)); }
  });

  document.addEventListener("keydown", (e) => {
    const escribiendo = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); lanzador.hidden ? abrir() : cerrar(); }
    else if (e.key === "/" && !escribiendo && lanzador.hidden) { e.preventDefault(); abrir(); }
    else if (e.key === "Escape" && !lanzador.hidden) { e.preventDefault(); if (entrada.value) { entrada.value = ""; entrada.dispatchEvent(new Event("input")); } else cerrar(); }
  });

  // ---- Campo de píxeles de la portada --------------------------------------
  const lienzo = $(".campo");
  if (lienzo) {
    const ctx = lienzo.getContext("2d");
    const paleta = [[228, 250, 255], [123, 221, 244], [89, 185, 233], [97, 147, 225], [138, 78, 186]];
    const paradas = [0, 0.3, 0.54, 0.77, 1];
    const LADO = 14;
    let ancho = 0, alto = 0, cols = 0, filas = 0, energia = new Float32Array(0), colores = [];
    let puntero = null, visible = true, ultimo = 0;

    const colorEn = (t) => {
      let i = 0;
      while (i < paradas.length - 2 && t > paradas[i + 1]) i++;
      const f = (t - paradas[i]) / (paradas[i + 1] - paradas[i]);
      return paleta[i].map((c, k) => Math.round(c + (paleta[i + 1][k] - c) * Math.min(1, Math.max(0, f))));
    };

    function medir() {
      const dpr = Math.min(devicePixelRatio || 1, 2);
      ancho = lienzo.clientWidth; alto = lienzo.clientHeight;
      lienzo.width = ancho * dpr; lienzo.height = alto * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      cols = Math.ceil(ancho / LADO); filas = Math.ceil(alto / LADO);
      energia = new Float32Array(cols * filas);
      colores = Array.from({ length: filas }, (_, f) => colorEn(f / Math.max(1, filas - 1)).join(","));
      if (quieto) estatico();
    }

    function estatico() {
      ctx.clearRect(0, 0, ancho, alto);
      for (let f = 0; f < filas; f++) for (let c = 0; c < cols; c++) {
        if ((c * 7 + f * 13) % 23 !== 0) continue;
        ctx.fillStyle = `rgba(${colores[f]},0.10)`;
        ctx.fillRect(c * LADO + 2, f * LADO + 2, LADO - 4, LADO - 4);
      }
    }

    function cuadro(t) {
      if (!visible) return;
      const dt = Math.min(0.05, (t - ultimo) / 1000 || 0.016);
      ultimo = t;
      // chispas sueltas, como píxeles que se encienden en una pantalla en reposo
      for (let n = 0; n < 2; n++) { const i = (Math.random() * energia.length) | 0; energia[i] = Math.max(energia[i], 0.35); }
      if (puntero) {
        const pc = Math.floor(puntero.x / LADO), pf = Math.floor(puntero.y / LADO), R = 5;
        for (let f = pf - R; f <= pf + R; f++) for (let c = pc - R; c <= pc + R; c++) {
          if (c < 0 || f < 0 || c >= cols || f >= filas) continue;
          const d = Math.hypot(c - pc, f - pf);
          if (d > R) continue;
          const i = f * cols + c;
          energia[i] = Math.min(1, energia[i] + (1 - d / R) * 0.14);
        }
      }
      ctx.clearRect(0, 0, ancho, alto);
      const decae = Math.pow(0.12, dt);
      for (let f = 0; f < filas; f++) {
        for (let c = 0; c < cols; c++) {
          const i = f * cols + c;
          const e = (energia[i] *= decae);
          if (e < 0.02) continue;
          ctx.fillStyle = `rgba(${colores[f]},${(e * 0.32).toFixed(3)})`;
          const m = e > 0.6 ? 1 : 2;
          ctx.fillRect(c * LADO + m, f * LADO + m, LADO - m * 2, LADO - m * 2);
        }
      }
      requestAnimationFrame(cuadro);
    }

    medir();
    addEventListener("resize", medir);
    if (!quieto) {
      const portada = lienzo.parentElement;
      portada.addEventListener("pointermove", (e) => { const r = lienzo.getBoundingClientRect(); puntero = { x: e.clientX - r.left, y: e.clientY - r.top }; });
      portada.addEventListener("pointerleave", () => { puntero = null; });
      new IntersectionObserver(([e]) => {
        const antes = visible;
        visible = e.isIntersecting && !document.hidden;
        if (visible && !antes) requestAnimationFrame(cuadro);
      }).observe(portada);
      document.addEventListener("visibilitychange", () => { if (!document.hidden) { visible = true; requestAnimationFrame(cuadro); } else visible = false; });
      requestAnimationFrame(cuadro);
    }
  }

  // ---- Terminal que escribe sola --------------------------------------------
  function escribir(pre) {
    const lineas = $$(".linea", pre);
    if (quieto) return;
    const textos = lineas.map((l) => l.innerHTML);
    lineas.forEach((l) => { l.innerHTML = ""; l.style.visibility = "hidden"; });
    const cursor = document.createElement("span");
    cursor.className = "cursor";
    let i = 0;
    const siguiente = () => {
      if (i >= lineas.length) { lineas[lineas.length - 1].append(cursor); return; }
      const l = lineas[i], html = textos[i];
      l.style.visibility = "visible";
      if (l.hasAttribute("data-orden")) {
        const texto = l.textContent || new DOMParser().parseFromString(html, "text/html").body.textContent;
        let k = 0;
        l.append(cursor);
        const tecla = () => {
          cursor.remove();
          l.textContent = texto.slice(0, ++k);
          l.append(cursor);
          if (k < texto.length) setTimeout(tecla, 28 + Math.random() * 40);
          else { i++; setTimeout(siguiente, 380); }
        };
        setTimeout(tecla, 300);
      } else {
        l.innerHTML = html;
        i++;
        setTimeout(siguiente, 90);
      }
    };
    siguiente();
  }
  const terminales = $$("[data-escribir], .terminal-suelta");
  if (terminales.length) {
    const vigia = new IntersectionObserver((entradas) => entradas.forEach((e) => {
      if (e.isIntersecting) { vigia.unobserve(e.target); escribir(e.target); }
    }), { threshold: 0.4 });
    terminales.forEach((t) => vigia.observe(t));
  }

  // ---- Ventanas en mosaico: el foco sigue al ratón ---------------------------
  $$("[data-escritorio]").forEach((escritorio) => {
    const ventanas = $$(".ventana", escritorio);
    const enfocar = (v) => ventanas.forEach((w) => w.classList.toggle("enfocada", w === v));
    enfocar(ventanas[0]);
    ventanas.forEach((v) => { v.addEventListener("pointerenter", () => enfocar(v)); v.addEventListener("focus", () => enfocar(v)); });
  });

  // ---- Secciones que aparecen al llegar ---------------------------------------
  if (!quieto && "IntersectionObserver" in window) {
    const piezas = $$(".seccion-dentro > *");
    const vigia = new IntersectionObserver((entradas) => entradas.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("visible"); vigia.unobserve(e.target); }
    }), { rootMargin: "0px 0px -8% 0px" });
    piezas.forEach((p) => { p.classList.add("aparece"); vigia.observe(p); });
  }

  // ---- Índice de la página: marca la sección que se lee -----------------------
  const enlacesToc = $$(".toc a");
  if (enlacesToc.length) {
    const porId = new Map(enlacesToc.map((a) => [decodeURIComponent(a.hash.slice(1)), a]));
    const titulos = [...porId.keys()].map((id) => document.getElementById(id)).filter(Boolean);
    const marcar = () => {
      let actual = titulos[0];
      for (const t of titulos) if (t.getBoundingClientRect().top < 120) actual = t;
      enlacesToc.forEach((a) => a.classList.toggle("activo", porId.get(actual?.id) === a));
    };
    addEventListener("scroll", marcar, { passive: true });
    marcar();
  }
})();
