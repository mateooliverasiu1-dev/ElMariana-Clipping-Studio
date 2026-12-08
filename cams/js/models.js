/* ==========================================================
   C.A.M.S — Modelos 3D procedurales (three.js r149)
   Todo se construye con geometría de código: no hay archivos
   de modelo externos. Nariz de cada vehículo apuntando a +X.
   ========================================================== */
(function () {
  "use strict";
  var T = window.THREE;
  if (!T) return;

  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function fadeTex() { // degradado para la flama de escape
    var c = document.createElement("canvas");
    c.width = 4; c.height = 64;
    var x = c.getContext("2d");
    var gr = x.createLinearGradient(0, 0, 0, 64);
    gr.addColorStop(0, "rgba(255,120,40,0)");
    gr.addColorStop(0.6, "rgba(255,150,70,0.55)");
    gr.addColorStop(1, "rgba(255,230,190,1)");
    x.fillStyle = gr;
    x.fillRect(0, 0, 4, 64);
    return new T.CanvasTexture(c);
  }

  /* ---------- materiales ---------- */
  function makeMats() {
    return {
      silver: new T.MeshStandardMaterial({ color: 0xc6cad0, metalness: 1, roughness: 0.26 }),
      steel: new T.MeshStandardMaterial({ color: 0x70757c, metalness: 0.95, roughness: 0.38 }),
      gun: new T.MeshStandardMaterial({ color: 0x1c1e22, metalness: 0.8, roughness: 0.4 }),
      black: new T.MeshStandardMaterial({ color: 0x0e0f11, metalness: 0.4, roughness: 0.65 }),
      copper: new T.MeshStandardMaterial({ color: 0xb4683c, metalness: 1, roughness: 0.3 }),
      glass: new T.MeshStandardMaterial({ color: 0x8a5a3e, metalness: 1, roughness: 0.1 }),
      rubber: new T.MeshStandardMaterial({ color: 0x121315, metalness: 0, roughness: 0.92 }),
      glow: new T.MeshBasicMaterial({ color: 0xff9a4d, map: fadeTex(), transparent: true, opacity: 0.9, depthWrite: false, side: T.DoubleSide }),
      blur: new T.MeshBasicMaterial({ color: 0xd8dde4, transparent: true, opacity: 0.07, depthWrite: false, side: T.DoubleSide }),
      ledC: new T.MeshBasicMaterial({ color: 0xff9a5c }),
      ledW: new T.MeshBasicMaterial({ color: 0xeef3ff })
    };
  }

  /* ---------- utilidades de geometría ---------- */
  function add(parent, geo, mat, x, y, z) {
    var m = new T.Mesh(geo, mat);
    m.position.set(x || 0, y || 0, z || 0);
    parent.add(m);
    return m;
  }
  // Perfil [radio, posición] girado alrededor del eje, luego acostado sobre X.
  function lathe(pts, segs) {
    var g = new T.LatheGeometry(pts.map(function (p) { return new T.Vector2(p[0], p[1]); }), segs || 32);
    g.rotateZ(-Math.PI / 2);
    return g;
  }
  // Placa extruida delgada a partir de un contorno [x, y].
  function plate(pts, depth) {
    var s = new T.Shape();
    s.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]);
    s.closePath();
    var b = Math.min(depth * 0.35, 0.03);
    var g = new T.ExtrudeGeometry(s, { depth: depth, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 1 });
    g.translate(0, 0, -depth / 2);
    return g;
  }
  function flat(pts, depth) { // placa horizontal (plano XZ)
    var g = plate(pts, depth);
    g.rotateX(Math.PI / 2);
    return g;
  }
  function tube(rTop, rBot, len, segs, open) { // cilindro sobre el eje X
    var g = new T.CylinderGeometry(rTop, rBot, len, segs || 24, 1, !!open);
    g.rotateZ(-Math.PI / 2);
    return g;
  }
  function ring(r, t, x) {
    var g = new T.TorusGeometry(r, t, 8, 48);
    g.rotateY(Math.PI / 2);
    g.translate(x || 0, 0, 0);
    return g;
  }
  function flame(M, r, len, x) {
    var g = new T.ConeGeometry(r, len, 20, 1, true);
    g.rotateZ(Math.PI / 2); // punta hacia -X
    var m = new T.Mesh(g, M.glow);
    m.position.x = x;
    return m;
  }

  /* ---------- AVIÓN RC (caza de ala delta) ---------- */
  function buildJet(M) {
    var g = new T.Group(), ud = { glow: [] };
    add(g, lathe([[0, -2.25], [0.16, -2.2], [0.27, -1.9], [0.32, -1.2], [0.33, 0.2], [0.29, 0.9], [0.2, 1.5], [0.09, 1.95], [0, 2.32]], 36), M.silver);
    add(g, ring(0.335, 0.014, 0.45), M.copper);
    var can = add(g, new T.SphereGeometry(0.5, 32, 16), M.glass, 1.02, 0.2, 0);
    can.scale.set(1.25, 0.42, 0.42);
    add(g, new T.BoxGeometry(1.5, 0.12, 0.22), M.gun, -0.35, 0.29, 0); // lomo
    add(g, flat([[0.6, 0], [-1.05, 1.85], [-1.45, 1.85], [-1.38, 0.25], [-1.38, -0.25], [-1.45, -1.85], [-1.05, -1.85]], 0.05), M.gun, 0, -0.05, 0);
    add(g, flat([[0.95, 0], [0.55, 0.78], [0.36, 0.78], [0.46, 0], [0.36, -0.78], [0.55, -0.78]], 0.03), M.gun, 0, 0.06, 0);
    [-1, 1].forEach(function (s) {
      add(g, new T.BoxGeometry(0.42, 0.03, 0.06), M.copper, -1.26, -0.05, s * 1.83); // punta de ala
      var fin = add(g, plate([[-0.95, 0], [-1.55, 0.92], [-1.92, 0.92], [-1.95, 0]], 0.04), M.gun, 0, 0.16, s * 0.3);
      fin.rotation.x = s * 0.3;
      var tip = add(fin, new T.BoxGeometry(0.36, 0.05, 0.05), M.copper, -1.74, 0.9, 0);
      tip.rotation.z = 0;
      add(g, new T.BoxGeometry(0.95, 0.3, 0.2), M.gun, 0.15, -0.06, s * 0.36); // tomas de aire
      add(g, tube(0.045, 0.045, 0.9), M.silver, -0.5, -0.17, s * 1.05); // carga bajo ala
      add(g, new T.ConeGeometry(0.045, 0.16, 12).rotateZ(-Math.PI / 2), M.copper, -0.0, -0.17, s * 1.05);
    });
    add(g, tube(0.26, 0.22, 0.34, 28, true), M.steel, -2.28, 0, 0);
    add(g, new T.CircleGeometry(0.2, 24).rotateY(-Math.PI / 2), M.copper, -2.2, 0, 0);
    var f = flame(M, 0.17, 0.8, -2.8); g.add(f); ud.glow.push(f);
    g.userData = ud;
    return g;
  }

  /* ---------- PLANEADOR ---------- */
  function buildGlider(M) {
    var g = new T.Group();
    add(g, lathe([[0, -2.05], [0.05, -1.95], [0.07, -0.5], [0.15, 0.55], [0.21, 1.15], [0.19, 1.6], [0.1, 1.92], [0, 2.02]], 32), M.silver);
    var can = add(g, new T.SphereGeometry(0.5, 32, 16), M.glass, 1.15, 0.14, 0);
    can.scale.set(1.05, 0.27, 0.27);
    [-1, 1].forEach(function (s) {
      var w = add(g, flat([[0.34, 0], [0.18, s * 2.7], [-0.04, s * 2.76], [-0.26, 0]], 0.04), M.gun, 0.4, 0.15, 0);
      w.rotation.x = -s * 0.07;
      add(w, new T.BoxGeometry(0.2, 0.035, 0.05), M.copper, 0.47, 0, s * 2.74);
    });
    add(g, plate([[-1.55, 0], [-1.86, 0.78], [-2.1, 0.78], [-2.06, 0]], 0.03), M.gun, 0, 0.02, 0);
    add(g, plate([[-1.98, 0.02], [-2.08, 0.72], [-2.12, 0.72], [-2.1, 0.02]], 0.035), M.copper, 0, 0.02, 0);
    add(g, flat([[-1.8, 0], [-1.92, 0.72], [-2.13, 0.72], [-2.13, -0.72], [-1.92, -0.72]], 0.025), M.gun, 0, 0.81, 0);
    add(g, ring(0.2, 0.01, 0.7), M.copper);
    return g;
  }

  /* ---------- DRON (cuadricóptero) ---------- */
  function buildDrone(M) {
    var g = new T.Group(), ud = { spin: [] };
    add(g, new T.CylinderGeometry(0.55, 0.62, 0.26, 8), M.gun);
    add(g, new T.CylinderGeometry(0.4, 0.5, 0.12, 8), M.silver, 0, 0.19, 0);
    add(g, new T.CylinderGeometry(0.2, 0.24, 0.06, 8), M.copper, 0, 0.27, 0);
    for (var k = 0; k < 4; k++) {
      var a = Math.PI / 4 + k * Math.PI / 2;
      var dx = Math.cos(a), dz = -Math.sin(a);
      var arm = add(g, new T.BoxGeometry(1.45, 0.08, 0.15), M.gun, dx * 0.95, 0.02, dz * 0.95);
      arm.rotation.y = a;
      var px = dx * 1.65, pz = dz * 1.65;
      add(g, new T.CylinderGeometry(0.13, 0.15, 0.22, 20), M.steel, px, 0.08, pz);
      add(g, new T.CylinderGeometry(0.157, 0.157, 0.05, 20), M.copper, px, 0.02, pz);
      add(g, new T.TorusGeometry(0.58, 0.016, 8, 56).rotateX(Math.PI / 2), M.silver, px, 0.22, pz);
      add(g, new T.CircleGeometry(0.55, 40).rotateX(-Math.PI / 2), M.blur, px, 0.22, pz);
      var prop = new T.Group();
      prop.position.set(px, 0.23, pz);
      add(prop, new T.BoxGeometry(1.04, 0.012, 0.085), M.black);
      add(prop, new T.CylinderGeometry(0.05, 0.05, 0.06, 12), M.copper, 0, 0.02, 0);
      prop.rotation.y = k * 0.7;
      prop.userData.dir = k % 2 ? 1 : -1;
      g.add(prop);
      ud.spin.push(prop);
      add(g, new T.SphereGeometry(0.035, 10, 8), dx > 0 ? M.ledC : M.ledW, px, -0.05, pz);
    }
    add(g, new T.SphereGeometry(0.17, 24, 16), M.gun, 0.55, -0.2, 0);
    add(g, tube(0.075, 0.075, 0.06, 20), M.glass, 0.72, -0.2, 0);
    [-1, 1].forEach(function (s) {
      add(g, new T.CylinderGeometry(0.025, 0.025, 0.36, 8), M.steel, 0.25, -0.3, s * 0.42);
      add(g, new T.CylinderGeometry(0.025, 0.025, 0.36, 8), M.steel, -0.25, -0.3, s * 0.42);
      add(g, tube(0.03, 0.03, 1.05, 10), M.silver, 0, -0.48, s * 0.42);
    });
    g.userData = ud;
    return g;
  }

  /* ---------- CARRO RC ---------- */
  function buildCar(M) {
    var g = new T.Group(), ud = { wheels: [] };
    add(g, new T.BoxGeometry(2.6, 0.1, 1.08), M.gun, 0, 0.24, 0);
    var body = [[-1.35, 0.3], [1.35, 0.3], [1.42, 0.44], [1.0, 0.55], [0.45, 0.62], [0.1, 0.94], [-0.6, 0.97], [-0.96, 0.74], [-1.35, 0.7]];
    add(g, plate(body, 0.96), M.silver);
    add(g, plate([[0.43, 0.635], [0.13, 0.93], [-0.57, 0.955], [-0.62, 0.66]], 1.02), M.glass, 0, 0.004, 0);
    add(g, new T.BoxGeometry(2.3, 0.05, 1.14), M.copper, -0.12, 0.47, 0);
    add(g, new T.BoxGeometry(0.4, 0.04, 1.2), M.gun, -1.22, 1.05, 0);
    [-1, 1].forEach(function (s) {
      add(g, new T.BoxGeometry(0.06, 0.3, 0.05), M.copper, -1.2, 0.88, s * 0.34);
      add(g, new T.BoxGeometry(0.06, 0.07, 0.2), M.ledW, 1.37, 0.43, s * 0.34);
      add(g, new T.BoxGeometry(0.04, 0.07, 0.22), M.ledC, -1.36, 0.6, s * 0.34);
      [-0.86, 0.86].forEach(function (x) {
        var w = new T.Group();
        w.position.set(x, 0.3, s * 0.62);
        add(w, new T.CylinderGeometry(0.31, 0.31, 0.26, 32).rotateX(Math.PI / 2), M.rubber);
        add(w, new T.CylinderGeometry(0.2, 0.2, 0.27, 6).rotateX(Math.PI / 2), M.silver);
        add(w, new T.CylinderGeometry(0.07, 0.07, 0.28, 12).rotateX(Math.PI / 2), M.copper);
        g.add(w);
        ud.wheels.push(w);
      });
    });
    g.userData = ud;
    return g;
  }

  /* ---------- MISIL RC (cohete) ---------- */
  function buildRocket(M) {
    var g = new T.Group(), ud = { glow: [] };
    add(g, lathe([[0, -1.92], [0.2, -1.92], [0.22, -1.82], [0.22, 1.0], [0.2, 1.36], [0.15, 1.7], [0.08, 1.96], [0, 2.12]], 40), M.silver);
    add(g, tube(0.226, 0.226, 0.7, 40), M.gun, 0.15, 0, 0);
    add(g, tube(0.226, 0.226, 0.12, 40), M.copper, -1.45, 0, 0);
    add(g, ring(0.214, 0.014, 1.12), M.copper);
    for (var k = 0; k < 4; k++) {
      var r = new T.Group();
      r.rotation.x = k * Math.PI / 2 + Math.PI / 4;
      add(r, plate([[-1.05, 0], [-1.72, 0.58], [-1.95, 0.58], [-1.9, 0]], 0.03), M.gun, 0, 0.17, 0);
      add(r, new T.BoxGeometry(0.24, 0.04, 0.045), M.copper, -1.83, 0.76, 0);
      add(r, plate([[0.8, 0], [0.6, 0.22], [0.44, 0.22], [0.48, 0]], 0.02), M.gun, 0, 0.18, 0);
      g.add(r);
    }
    add(g, tube(0.15, 0.11, 0.2, 24, true), M.steel, -2.0, 0, 0);
    var f = flame(M, 0.12, 0.7, -2.45); g.add(f); ud.glow.push(f);
    g.userData = ud;
    return g;
  }

  var BUILDERS = { avion: buildJet, planeador: buildGlider, dron: buildDrone, carro: buildCar, misil: buildRocket };

  // Envuelve un modelo: centrado en el origen y escalado a un tamaño máximo.
  function fitted(key, M, size) {
    var inner = BUILDERS[key](M);
    var box = new T.Box3().setFromObject(inner);
    var c = box.getCenter(new T.Vector3());
    var s = box.getSize(new T.Vector3());
    inner.position.sub(c);
    var wrap = new T.Group();
    wrap.add(inner);
    wrap.scale.setScalar(size / Math.max(s.x, s.z));
    wrap.userData.inner = inner;
    wrap.userData.key = key;
    return wrap;
  }

  /* ---------- entorno de estudio (reflejos metálicos) ---------- */
  function studioEnv(renderer) {
    var pm = new T.PMREMGenerator(renderer);
    var s = new T.Scene();
    s.add(new T.Mesh(new T.BoxGeometry(24, 14, 24), new T.MeshBasicMaterial({ color: 0x0b0b0d, side: T.BackSide })));
    function panel(w, h, col, k, pos, rot) {
      var m = new T.MeshBasicMaterial({ color: col, side: T.DoubleSide });
      m.color.multiplyScalar(k);
      var p = new T.Mesh(new T.PlaneGeometry(w, h), m);
      p.position.set(pos[0], pos[1], pos[2]);
      p.rotation.set(rot[0], rot[1], 0);
      s.add(p);
    }
    panel(14, 1.4, 0xffffff, 3, [0, 6.8, 0], [Math.PI / 2, 0]);
    panel(8, 0.7, 0xffffff, 2.2, [0, 6.8, -5], [Math.PI / 2, 0]);
    panel(5, 9, 0xdfe4ec, 1.6, [-11.8, 0.5, 0], [0, Math.PI / 2]);
    panel(4, 9, 0xb4683c, 1.8, [11.8, 0, 3], [0, -Math.PI / 2]);
    panel(12, 1.2, 0x9aa0a8, 1.1, [0, 1, -11.8], [0, 0]);
    panel(12, 2, 0x2a2c30, 1, [0, -6.8, 0], [-Math.PI / 2, 0]);
    var tex = pm.fromScene(s, 0.035).texture;
    pm.dispose();
    return tex;
  }

  function shadowTex() {
    var c = document.createElement("canvas");
    c.width = c.height = 128;
    var x = c.getContext("2d");
    var gr = x.createRadialGradient(64, 64, 4, 64, 64, 64);
    gr.addColorStop(0, "rgba(0,0,0,0.75)");
    gr.addColorStop(1, "rgba(0,0,0,0)");
    x.fillStyle = gr;
    x.fillRect(0, 0, 128, 128);
    return new T.CanvasTexture(c);
  }

  /* ---------- visor genérico ---------- */
  function Viewer(canvas, mode) {
    var renderer;
    try {
      renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    } catch (e) {
      return null;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.outputEncoding = T.sRGBEncoding;
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.setClearColor(0x000000, 0);

    var scene = new T.Scene();
    scene.environment = studioEnv(renderer);
    var M = makeMats();
    var camera = new T.PerspectiveCamera(mode === "hero" ? 34 : 30, 1, 0.1, 100);

    var key = new T.DirectionalLight(0xffffff, 1.7);
    key.position.set(4, 7, 4);
    var rim = new T.DirectionalLight(0xd2784a, 1.3);
    rim.position.set(-6, 1.5, -5);
    var fill = new T.DirectionalLight(0xc8d0dc, 0.55);
    fill.position.set(-1, 2, 8);
    scene.add(key, rim, fill, new T.AmbientLight(0x404650, 0.35));

    var state = { visible: true, t: 0, w: 1, h: 1, px: 0, py: 0 };
    var api = { scene: scene, camera: camera, renderer: renderer, M: M, state: state };
    var clock = new T.Clock();

    function resize() {
      var r = canvas.parentElement.getBoundingClientRect();
      var w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height));
      if (w === state.w && h === state.h) return;
      state.w = w; state.h = h;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      if (api.onResize) api.onResize(w, h);
      camera.updateProjectionMatrix();
    }
    var ro = new ResizeObserver(resize);
    ro.observe(canvas.parentElement);
    var io = new IntersectionObserver(function (en) { state.visible = en[0].isIntersecting; }, { rootMargin: "80px" });
    io.observe(canvas);

    function loop() {
      requestAnimationFrame(loop);
      var dt = Math.min(clock.getDelta(), 0.05);
      if (!state.visible || document.hidden) return;
      state.t += REDUCED ? dt * 0.15 : dt;
      if (api.tick) api.tick(dt, state.t);
      renderer.render(scene, camera);
    }
    api.start = function () { resize(); loop(); };
    return api;
  }

  function animateParts(model, dt, t) {
    var ud = model.userData.inner.userData || {};
    var k = REDUCED ? 0.15 : 1;
    (ud.spin || []).forEach(function (p) { p.rotation.y += p.userData.dir * dt * 28 * k; });
    (ud.wheels || []).forEach(function (w) { w.rotation.z -= dt * 3 * k; });
    (ud.glow || []).forEach(function (f, i) {
      var s = 0.85 + Math.sin(t * 31 + i) * 0.08 + Math.sin(t * 17.3) * 0.07;
      f.scale.set(s, 1, 1);
      f.material.opacity = 0.55 + s * 0.3;
    });
  }

  /* ---------- HERO: caza volando sobre la cuadrícula ---------- */
  function createHero(canvas) {
    var v = Viewer(canvas, "hero");
    if (!v) return null;
    var T3 = T, scene = v.scene, cam = v.camera;
    scene.fog = new T3.Fog(0x0a0a0b, 7, 24);

    var jet = fitted("avion", v.M, 4.6);
    scene.add(jet);

    var grid = new T3.GridHelper(80, 80, 0x8a4b2a, 0x26282c);
    grid.position.y = -1.9;
    grid.material.transparent = true;
    grid.material.opacity = 0.75;
    scene.add(grid);

    var N = 260, pos = new Float32Array(N * 3);
    for (var i = 0; i < N; i++) {
      pos[i * 3] = Math.random() * 30 - 15;
      pos[i * 3 + 1] = Math.random() * 7 - 2.5;
      pos[i * 3 + 2] = Math.random() * 16 - 9;
    }
    var pg = new T3.BufferGeometry();
    pg.setAttribute("position", new T3.BufferAttribute(pos, 3));
    var pts = new T3.Points(pg, new T3.PointsMaterial({ color: 0xc6cad0, size: 0.035, transparent: true, opacity: 0.55, depthWrite: false }));
    scene.add(pts);

    var shadow = new T3.Mesh(new T3.PlaneGeometry(5, 2.4), new T3.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false, opacity: 0.6 }));
    shadow.rotation.x = -Math.PI / 2;
    shadow.position.y = -1.88;
    scene.add(shadow);

    var base = new T3.Vector3(4.2, 1.5, 6.6);
    var look = new T3.Vector3(0, -0.15, 0);
    v.onResize = function (w, h) {
      var a = w / h;
      var d = a < 1 ? 1.22 : a < 1.4 ? 1.1 : 1;
      cam.position.copy(base).multiplyScalar(d);
      cam.lookAt(look);
      if (a >= 1.15) cam.setViewOffset(w, h, -w * 0.2, h * 0.04, w, h);
      else cam.setViewOffset(w, h, 0, h * 0.02, w, h);
    };
    window.addEventListener("pointermove", function (e) {
      v.state.px = e.clientX / window.innerWidth - 0.5;
      v.state.py = e.clientY / window.innerHeight - 0.5;
    }, { passive: true });

    var roll = 0;
    v.tick = function (dt, t) {
      roll = Math.sin(t * 0.55) * 0.32 + Math.sin(t * 0.21) * 0.12;
      jet.rotation.set(roll, -0.08 + v.state.px * 0.25, Math.sin(t * 0.37) * 0.06 - v.state.py * 0.1);
      jet.position.y = Math.sin(t * 0.8) * 0.12 + 0.15;
      jet.position.z = Math.sin(t * 0.55 - 0.6) * 0.25;
      grid.position.x = -((t * 3.2) % 1);
      shadow.position.z = jet.position.z;
      shadow.scale.setScalar(1 - jet.position.y * 0.1);
      var p = pg.attributes.position.array;
      for (var i = 0; i < N; i++) {
        p[i * 3] -= dt * (REDUCED ? 1 : 9);
        if (p[i * 3] < -15) p[i * 3] += 30;
      }
      pg.attributes.position.needsUpdate = true;
      animateParts(jet, dt, t);
      v.roll = roll;
    };
    v.start();
    return v;
  }

  /* ---------- HANGAR: plataforma con modelos intercambiables ---------- */
  function createHangar(canvas) {
    var v = Viewer(canvas, "hangar");
    if (!v) return null;
    var scene = v.scene, cam = v.camera, M = v.M;

    var deck = new T.Group();
    deck.position.y = -1.35;
    add(deck, new T.CylinderGeometry(2.6, 2.75, 0.16, 72), M.gun);
    add(deck, new T.TorusGeometry(2.6, 0.022, 8, 96).rotateX(Math.PI / 2), M.copper, 0, 0.08, 0);
    var pg = new T.PolarGridHelper(2.45, 12, 5, 72, 0x8a4b2a, 0x34373c);
    pg.position.y = 0.085;
    deck.add(pg);
    var sh = add(deck, new T.PlaneGeometry(4.6, 4.6), new T.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false, opacity: 0.85 }), 0, 0.09, 0);
    sh.rotation.x = -Math.PI / 2;
    scene.add(deck);

    var holder = new T.Group();
    scene.add(holder);
    var cache = {}, current = null, next = null, swap = 1;
    var SIZE = { planeador: 4.9, carro: 3.4, dron: 3.9 };
    function get(k) { return cache[k] || (cache[k] = fitted(k, M, SIZE[k] || 4.0)); }

    v.setModel = function (k) {
      if (!BUILDERS[k] || (current && current.userData.key === k && !next)) return;
      next = get(k);
      swap = current ? 0 : 0.5;
    };

    var rotY = -0.6, rotX = 0.12, vel = 0, drag = null;
    canvas.addEventListener("pointerdown", function (e) {
      drag = { x: e.clientX, y: e.clientY, id: e.pointerId };
      vel = 0;
    });
    window.addEventListener("pointermove", function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      drag.x = e.clientX; drag.y = e.clientY;
      vel = dx * 0.008;
      rotY += vel;
      rotX = Math.max(-0.35, Math.min(0.7, rotX + dy * 0.004));
    });
    window.addEventListener("pointerup", function () { drag = null; });
    window.addEventListener("pointercancel", function () { drag = null; });
    v.nudge = function (a) { vel = a; };

    v.onResize = function (w, h) {
      var a = w / h;
      var d = a < 0.9 ? 1.5 : a < 1.25 ? 1.2 : 1;
      cam.position.set(0, 2.0 * d, 9.2 * d);
      cam.lookAt(0, -0.55, 0);
    };

    v.tick = function (dt, t) {
      if (next) {
        swap += dt * 3.2;
        if (swap >= 0.5 && current !== next) {
          if (current) holder.remove(current);
          current = next;
          holder.add(current);
        }
        if (swap >= 1) { swap = 1; next = null; }
      }
      var s = swap < 0.5 ? 1 - swap * 2 : (swap - 0.5) * 2;
      s = 1 - Math.pow(1 - s, 3);
      holder.scale.setScalar(Math.max(0.001, s));
      if (!drag) {
        vel *= 0.94;
        rotY += vel + (REDUCED ? 0 : dt * 0.25);
      }
      holder.rotation.set(rotX, rotY, 0);
      holder.position.y = Math.sin(t * 1.3) * 0.07 + 0.05;
      if (current) animateParts(current, dt, t);
    };
    v.start();
    return v;
  }

  window.CAMS3D = { createHero: createHero, createHangar: createHangar };
})();
