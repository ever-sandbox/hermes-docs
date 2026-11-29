/*
 * Diagramas Mermaid do site público, com ampliação em tela cheia.
 *
 * O mkdocs.site.yml gera os diagramas como <pre class="hermes-mermaid"><code>...</code></pre>,
 * fora da integração do Material (que desenha num shadow DOM fechado, onde este script não chega).
 * Aqui o Mermaid é carregado sob demanda (versão fixa, com SRI), cada diagrama vira um SVG dentro
 * de um <figure> com botão "Ampliar", e o modal oferece zoom (roda, pinça, + / − / 0) e arrastar.
 *
 * Funciona com navigation.instant (document$ do Material) e redesenha ao trocar claro/escuro.
 * No TechDocs (Backstage) este arquivo não é carregado.
 */
(function () {
  "use strict";

  var MERMAID_SRC = "https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js";
  var MERMAID_SRI = "sha384-EOXBFmc3gx5mb+vn0vPvvGqACToJD24hhacX5Yx+8NUUQrHIle/Qi5Bg9o3zKwW2";

  var MIN_SCALE = 0.2;
  var MAX_SCALE = 8;
  var STEP = 1.25;

  var ICONS = {
    expand:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    plus:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    minus:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    reset:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    fullscreen:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8V3h5M21 8V3h-5M3 16v5h5M21 16v5h-5M8 8h8v8H8z" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    close:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
  };

  var loader = null;
  var counter = 0;

  /* ---------------- Carregar e configurar o Mermaid ---------------- */

  function loadMermaid() {
    if (window.mermaid && typeof window.mermaid.render === "function") {
      return Promise.resolve(window.mermaid);
    }
    if (!loader) {
      loader = new Promise(function (resolve, reject) {
        var s = document.createElement("script");
        s.src = MERMAID_SRC;
        s.integrity = MERMAID_SRI;
        s.crossOrigin = "anonymous";
        s.referrerPolicy = "no-referrer";
        s.onload = function () {
          resolve(window.mermaid);
        };
        s.onerror = function () {
          loader = null;
          reject(new Error("não foi possível carregar o Mermaid"));
        };
        document.head.appendChild(s);
      });
    }
    return loader;
  }

  function isDark() {
    return document.body.getAttribute("data-md-color-scheme") === "slate";
  }

  function mermaidConfig() {
    var font = getComputedStyle(document.body).getPropertyValue("--md-text-font-family") ||
      "Inter, system-ui, sans-serif";
    var common = {
      startOnLoad: false,
      securityLevel: "strict",
      theme: "base",
      fontFamily: font,
      flowchart: { curve: "basis", padding: 12, htmlLabels: true },
      sequence: { actorFontSize: 15, messageFontSize: 15, noteFontSize: 14 }
    };
    common.themeVariables = isDark()
      ? {
          darkMode: true,
          fontFamily: font,
          background: "#161b28",
          primaryColor: "#1e2a4a",
          primaryTextColor: "#e2e8f0",
          primaryBorderColor: "#60a5fa",
          secondaryColor: "#3a2a0a",
          secondaryTextColor: "#fde68a",
          secondaryBorderColor: "#f59e0b",
          tertiaryColor: "#1b2232",
          tertiaryTextColor: "#e2e8f0",
          tertiaryBorderColor: "#475569",
          lineColor: "#94a3b8",
          textColor: "#e2e8f0",
          mainBkg: "#1e2a4a",
          nodeBorder: "#60a5fa",
          clusterBkg: "#141a28",
          clusterBorder: "#334155",
          edgeLabelBackground: "#161b28",
          actorBkg: "#1e2a4a",
          actorBorder: "#60a5fa",
          actorTextColor: "#e2e8f0",
          signalColor: "#cbd5e1",
          signalTextColor: "#e2e8f0",
          noteBkgColor: "#3a2a0a",
          noteTextColor: "#fde68a",
          noteBorderColor: "#f59e0b"
        }
      : {
          darkMode: false,
          fontFamily: font,
          background: "#f8fafc",
          primaryColor: "#e8eefc",
          primaryTextColor: "#0f172a",
          primaryBorderColor: "#1e3a8a",
          secondaryColor: "#fef3c7",
          secondaryTextColor: "#422006",
          secondaryBorderColor: "#d97706",
          tertiaryColor: "#f1f5f9",
          tertiaryTextColor: "#0f172a",
          tertiaryBorderColor: "#94a3b8",
          lineColor: "#475569",
          textColor: "#0f172a",
          mainBkg: "#e8eefc",
          nodeBorder: "#1e3a8a",
          clusterBkg: "#f1f5f9",
          clusterBorder: "#cbd5e1",
          edgeLabelBackground: "#f8fafc",
          actorBkg: "#e8eefc",
          actorBorder: "#1e3a8a",
          actorTextColor: "#0f172a",
          signalColor: "#334155",
          signalTextColor: "#0f172a",
          noteBkgColor: "#fef3c7",
          noteTextColor: "#422006",
          noteBorderColor: "#d97706"
        };
    return common;
  }

  /* ---------------- Desenhar os diagramas da página ---------------- */

  function button(cls, icon, label) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = cls;
    b.innerHTML = icon;
    b.title = label;
    b.setAttribute("aria-label", label);
    return b;
  }

  // Troca cada <pre class="hermes-mermaid"> por um <figure> que guarda o código-fonte.
  function prepare() {
    var blocks = document.querySelectorAll("pre.hermes-mermaid");
    Array.prototype.forEach.call(blocks, function (pre) {
      var source = (pre.querySelector("code") || pre).textContent;
      var fig = document.createElement("figure");
      fig.className = "hermes-diagram";
      fig.dataset.source = source;
      var canvas = document.createElement("div");
      canvas.className = "hermes-diagram__canvas";
      canvas.setAttribute("role", "button");
      canvas.tabIndex = 0;
      canvas.setAttribute("aria-label", "Diagrama. Clique para ampliar.");
      var zoom = button("hermes-diagram__zoom", ICONS.expand, "Ampliar diagrama");
      fig.appendChild(canvas);
      fig.appendChild(zoom);
      pre.replaceWith(fig);

      function open() {
        if (fig.querySelector("svg")) openModal(fig);
      }
      zoom.addEventListener("click", open);
      canvas.addEventListener("click", open);
      canvas.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
    return document.querySelectorAll("figure.hermes-diagram");
  }

  function renderAll() {
    var figures = prepare();
    if (!figures.length) return Promise.resolve();
    return loadMermaid()
      .then(function (mermaid) {
        mermaid.initialize(mermaidConfig());
        var chain = Promise.resolve();
        Array.prototype.forEach.call(figures, function (fig) {
          chain = chain.then(function () {
            return renderOne(mermaid, fig);
          });
        });
        return chain;
      })
      .catch(function (err) {
        Array.prototype.forEach.call(figures, function (fig) {
          showSource(fig, err);
        });
      });
  }

  function renderOne(mermaid, fig) {
    var id = "hermes-mmd-" + ++counter;
    var canvas = fig.querySelector(".hermes-diagram__canvas");
    return mermaid
      .render(id, fig.dataset.source)
      .then(function (out) {
        canvas.innerHTML = out.svg;
        if (out.bindFunctions) out.bindFunctions(canvas);
        fig.classList.remove("hermes-diagram--error");
      })
      .catch(function (err) {
        var orphan = document.getElementById("d" + id);
        if (orphan) orphan.remove();
        showSource(fig, err);
      });
  }

  // Sem Mermaid (offline, bloqueado ou erro de sintaxe): mostra o código-fonte.
  function showSource(fig, err) {
    var canvas = fig.querySelector(".hermes-diagram__canvas");
    fig.classList.add("hermes-diagram--error");
    var pre = document.createElement("pre");
    pre.textContent = fig.dataset.source;
    canvas.innerHTML = "";
    canvas.appendChild(pre);
    if (window.console) console.warn("[diagramas] " + (err && err.message ? err.message : err));
  }

  /* ---------------- Modal com zoom e arrastar ---------------- */

  var modal = null;

  function buildModal() {
    var dlg = document.createElement("dialog");
    dlg.className = "hermes-zoom";
    dlg.setAttribute("aria-label", "Diagrama ampliado");

    var bar = document.createElement("div");
    bar.className = "hermes-zoom__toolbar";
    var bIn = button("hermes-zoom__btn", ICONS.plus, "Aproximar (+)");
    var bOut = button("hermes-zoom__btn", ICONS.minus, "Afastar (−)");
    var bReset = button("hermes-zoom__btn", ICONS.reset, "Ajustar à tela (0)");
    var bFull = button("hermes-zoom__btn", ICONS.fullscreen, "Tela cheia (F)");
    var bClose = button("hermes-zoom__btn hermes-zoom__btn--close", ICONS.close, "Fechar (Esc)");
    var level = document.createElement("span");
    level.className = "hermes-zoom__level";
    level.setAttribute("aria-live", "polite");
    bar.append(bOut, level, bIn, bReset);
    if (document.fullscreenEnabled) bar.append(bFull);
    bar.append(bClose);

    var stage = document.createElement("div");
    stage.className = "hermes-zoom__stage";
    var content = document.createElement("div");
    content.className = "hermes-zoom__content";
    stage.appendChild(content);

    var hint = document.createElement("p");
    hint.className = "hermes-zoom__hint";
    hint.textContent = "Roda do mouse ou pinça para zoom · arraste para mover · Esc para fechar";

    dlg.append(bar, stage, hint);
    document.body.appendChild(dlg);

    var st = { scale: 1, x: 0, y: 0, w: 0, h: 0 };
    var pointers = new Map();
    var gesture = null;

    function apply() {
      content.style.transform =
        "translate(" + st.x + "px," + st.y + "px) scale(" + st.scale + ")";
      level.textContent = Math.round(st.scale * 100) + "%";
    }

    function clamp(v) {
      return Math.min(MAX_SCALE, Math.max(MIN_SCALE, v));
    }

    // Zoom mantendo o ponto (cx, cy) do palco parado sob o cursor/dedos.
    function zoomAt(factor, cx, cy) {
      var next = clamp(st.scale * factor);
      var k = next / st.scale;
      st.x = cx - (cx - st.x) * k;
      st.y = cy - (cy - st.y) * k;
      st.scale = next;
      apply();
    }

    function center() {
      var r = stage.getBoundingClientRect();
      return { x: r.width / 2, y: r.height / 2 };
    }

    function fit() {
      var r = stage.getBoundingClientRect();
      var pad = 32;
      var s = Math.min((r.width - pad * 2) / st.w, (r.height - pad * 2) / st.h);
      st.scale = clamp(Math.min(s, 3));
      st.x = (r.width - st.w * st.scale) / 2;
      st.y = (r.height - st.h * st.scale) / 2;
      apply();
    }

    function local(e) {
      var r = stage.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    }

    stage.addEventListener(
      "wheel",
      function (e) {
        e.preventDefault();
        var p = local(e);
        var dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
        zoomAt(Math.exp(-dy * 0.0015), p.x, p.y);
      },
      { passive: false }
    );

    stage.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      stage.setPointerCapture(e.pointerId);
      pointers.set(e.pointerId, local(e));
      startGesture(e);
    });

    function startGesture(e) {
      var pts = Array.from(pointers.values());
      if (pts.length === 1) {
        gesture = {
          kind: "pan",
          sx: pts[0].x,
          sy: pts[0].y,
          ox: st.x,
          oy: st.y,
          moved: false,
          onContent: e ? content.contains(e.target) : true
        };
      } else if (pts.length === 2) {
        gesture = {
          kind: "pinch",
          dist: Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y),
          moved: true
        };
      }
      stage.classList.toggle("is-grabbing", !!gesture);
    }

    stage.addEventListener("pointermove", function (e) {
      if (!pointers.has(e.pointerId) || !gesture) return;
      pointers.set(e.pointerId, local(e));
      var pts = Array.from(pointers.values());
      if (gesture.kind === "pan" && pts.length === 1) {
        var dx = pts[0].x - gesture.sx;
        var dy = pts[0].y - gesture.sy;
        if (Math.abs(dx) + Math.abs(dy) > 4) gesture.moved = true;
        st.x = gesture.ox + dx;
        st.y = gesture.oy + dy;
        apply();
      } else if (gesture.kind === "pinch" && pts.length === 2) {
        var d = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
        if (gesture.dist > 0) {
          zoomAt(d / gesture.dist, (pts[0].x + pts[1].x) / 2, (pts[0].y + pts[1].y) / 2);
        }
        gesture.dist = d;
      }
    });

    function endPointer(e) {
      if (!pointers.has(e.pointerId)) return;
      pointers.delete(e.pointerId);
      var g = gesture;
      // Clique simples fora do diagrama (sem arrastar) fecha o modal.
      if (e.type === "pointerup" && g && g.kind === "pan" && !g.moved && !g.onContent) {
        close();
        return;
      }
      gesture = null;
      if (pointers.size > 0) startGesture(null);
      stage.classList.toggle("is-grabbing", !!gesture);
    }
    stage.addEventListener("pointerup", endPointer);
    stage.addEventListener("pointercancel", endPointer);

    bIn.addEventListener("click", function () {
      var c = center();
      zoomAt(STEP, c.x, c.y);
    });
    bOut.addEventListener("click", function () {
      var c = center();
      zoomAt(1 / STEP, c.x, c.y);
    });
    bReset.addEventListener("click", fit);
    bFull.addEventListener("click", toggleFullscreen);
    bClose.addEventListener("click", close);

    // Clique no fundo do próprio <dialog> (fora do palco e da barra) também fecha.
    dlg.addEventListener("click", function (e) {
      if (e.target === dlg) close();
    });

    dlg.addEventListener("keydown", function (e) {
      var c = center();
      if (e.key === "+" || e.key === "=") zoomAt(STEP, c.x, c.y);
      else if (e.key === "-" || e.key === "_") zoomAt(1 / STEP, c.x, c.y);
      else if (e.key === "0") fit();
      else if (e.key === "f" || e.key === "F") toggleFullscreen();
      else if (e.key === "ArrowLeft") (st.x += 40), apply();
      else if (e.key === "ArrowRight") (st.x -= 40), apply();
      else if (e.key === "ArrowUp") (st.y += 40), apply();
      else if (e.key === "ArrowDown") (st.y -= 40), apply();
      else return;
      e.preventDefault();
    });

    // Esc: o <dialog> dispara "cancel"; se estiver em tela cheia, o navegador sai dela primeiro.
    dlg.addEventListener("close", function () {
      content.innerHTML = "";
      pointers.clear();
      gesture = null;
      document.documentElement.classList.remove("hermes-zoom-open");
      if (document.fullscreenElement === dlg) document.exitFullscreen();
      if (modal.returnFocus) modal.returnFocus.focus({ preventScroll: true });
    });

    function toggleFullscreen() {
      if (!document.fullscreenEnabled) return;
      if (document.fullscreenElement) document.exitFullscreen();
      else dlg.requestFullscreen().catch(function () {});
    }
    document.addEventListener("fullscreenchange", function () {
      if (dlg.open) requestAnimationFrame(fit);
    });
    window.addEventListener("resize", function () {
      if (dlg.open) fit();
    });

    function close() {
      if (dlg.open) dlg.close();
    }

    return {
      dialog: dlg,
      returnFocus: null,
      show: function (svg, w, h) {
        content.innerHTML = "";
        content.appendChild(svg);
        st.w = w;
        st.h = h;
        content.style.width = w + "px";
        content.style.height = h + "px";
        document.documentElement.classList.add("hermes-zoom-open");
        dlg.showModal();
        bClose.focus({ preventScroll: true });
        requestAnimationFrame(fit);
      },
      close: close
    };
  }

  function openModal(fig) {
    var svg = fig.querySelector(".hermes-diagram__canvas svg");
    if (!svg) return;
    if (!modal || !document.body.contains(modal.dialog)) modal = buildModal();

    // Tamanho natural do diagrama, a partir do viewBox.
    var vb = svg.viewBox && svg.viewBox.baseVal;
    var box = svg.getBoundingClientRect();
    var w = vb && vb.width ? vb.width : box.width;
    var h = vb && vb.height ? vb.height : box.height;

    var clone = svg.cloneNode(true);
    clone.removeAttribute("style");
    clone.setAttribute("width", w);
    clone.setAttribute("height", h);
    clone.style.maxWidth = "none";

    modal.returnFocus = fig.querySelector(".hermes-diagram__zoom");
    modal.show(clone, w, h);
  }

  /* ---------------- Ciclo de vida ---------------- */

  // Ao trocar claro/escuro, redesenha com as cores do novo esquema.
  var lastScheme = null;
  function watchScheme() {
    lastScheme = isDark();
    new MutationObserver(function () {
      var dark = isDark();
      if (dark === lastScheme) return;
      lastScheme = dark;
      if (modal && modal.dialog.open) modal.close();
      var figures = document.querySelectorAll("figure.hermes-diagram");
      if (!figures.length || !window.mermaid) return;
      window.mermaid.initialize(mermaidConfig());
      var chain = Promise.resolve();
      Array.prototype.forEach.call(figures, function (fig) {
        chain = chain.then(function () {
          return renderOne(window.mermaid, fig);
        });
      });
    }).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
  }

  // O script entra no fim do <body> (extra_javascript), depois do bundle do Material.
  watchScheme();
  if (window.document$ && typeof window.document$.subscribe === "function") {
    // navigation.instant: o Material emite a cada página carregada (inclusive a primeira).
    window.document$.subscribe(function () {
      if (modal && modal.dialog.open) modal.close();
      renderAll();
    });
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", renderAll);
  } else {
    renderAll();
  }
})();
