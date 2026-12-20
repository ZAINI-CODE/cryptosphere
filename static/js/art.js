export function sky(canvas) {
  const c = canvas.getContext("2d");
  let tick = 0,
    x = 0,
    y = 0,
    visible = false,
    frame,
    last = 0;
  function draw() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight,
      d = Math.min(devicePixelRatio, 2);
    if (!w || !h) return;
    if (
      canvas.width !== Math.floor(w * d) ||
      canvas.height !== Math.floor(h * d)
    ) {
      canvas.width = w * d;
      canvas.height = h * d;
    }
    const s = Math.min(h / 425, w / 610) * d;
    c.setTransform(s, 0, 0, s, canvas.width / 2, canvas.height * 0.475);
    c.clearRect((-w * d) / s, (-h * d) / s, (w * d * 2) / s, (h * d * 2) / s);
    function glow(a, b, r, hue) {
      let g = c.createRadialGradient(a, b, 0, a, b, r);
      g.addColorStop(0, hue);
      g.addColorStop(1, "transparent");
      c.fillStyle = g;
      c.fillRect(a - r, b - r, r * 2, r * 2);
    }
    function line(points, stroke, width = 1) {
      c.beginPath();
      points.forEach(([a, b], i) => (i ? c.lineTo(a, b) : c.moveTo(a, b)));
      c.strokeStyle = stroke;
      c.lineWidth = width;
      c.stroke();
    }
    function node(a, b, r, hue) {
      c.fillStyle = hue;
      c.beginPath();
      c.arc(a, b, r, 0, 7);
      c.fill();
    }
    glow(0, 24, 278, "#7237ff99");
    for (let i = 0; i < 240; i++)
      node(
        Math.sin(i * 719) * 585,
        Math.cos(i * 43) * 185 + Math.sin(tick + i) * 6,
        0.5 + (i % 4) * 0.27,
        i % 2 ? "#a577ff99" : "#568ffdaa",
      );
    c.save();
    c.translate(x * 10, y * 5);
    const R = 153;
    const sphere = (a, b) => {
      const X = R * Math.cos(a) * Math.sin(b),
        Y = R * Math.sin(a),
        Z = R * Math.cos(a) * Math.cos(b);
      return [X * 0.94 - Y * 0.342, Y * 0.94 + X * 0.342, Z];
    };
    let vertices = [];
    for (let i = 0; i <= 30; i++) {
      let row = [];
      for (let j = 0; j <= 54; j++) {
        let p = sphere(
          (i / 30 - 0.5) * Math.PI,
          (j * Math.PI) / 27 + tick * 0.14 + i * 0.054,
        );
        row.push(p);
        if (i && j) {
          line(
            [row[j - 1], p, vertices[j], row[j - 1]],
            p[2] > 0 ? "#9679ff77" : "#716cff30",
            0.65,
          );
          if ((i * 17 + j * 31) % 23 === 0) node(p[0], p[1], 1.45, "#acacff");
        }
      }
      vertices = row;
    }
    for (let j = 0; j < 3; j++) {
      let a = j * 0.32 - 0.32;
      let orbit = (t) => [
        Math.cos(t) * 330 * Math.cos(a) - Math.sin(t) * 53 * Math.sin(a),
        Math.cos(t) * 330 * Math.sin(a) + Math.sin(t) * 53 * Math.cos(a),
      ];
      let g = c.createLinearGradient(-330, 0, 330, 0);
      g.addColorStop(0, "#409dff14");
      g.addColorStop(0.22, "#6aaaffaa");
      g.addColorStop(0.7, "#b076ffcc");
      g.addColorStop(1, "#db7bff14");
      line(
        Array.from({ length: 142 }, (_, i) => orbit((i * Math.PI) / 70)),
        g,
        1,
      );
      for (let i = 0; i < 5; i++) {
        let [u, v] = orbit(i * 1.257 + j * 0.8 + tick * 0.22);
        glow(u, v, 15, u > 0 ? "#d947ff" : "#439aff");
        node(u, v, 2.6, "white");
      }
    }
    glow(0, 0, 142, "#4212d3");
    c.translate(0, Math.sin(tick) * 4);
    let path = new Path2D(
      "M 0 -98 Q 46 -70 86 -62 C 88 16 74 63 0 105 C -74 63 -88 16 -86 -62 Q -46 -70 0 -98Z",
    );
    let gradient = (...colors) => {
      let g = c.createLinearGradient(-28, -88, 22, 102);
      colors.forEach((v, i) => g.addColorStop(i / (colors.length - 1), v));
      return g;
    };
    c.shadowColor = "#8949ff";
    c.shadowBlur = 28 * s;
    c.fillStyle = gradient("#262058", "#5930c9", "#8941ff", "#ffeaff");
    c.fill(path);
    c.shadowBlur = 0;
    c.strokeStyle = gradient("#988cff", "#633ad9", "#fff");
    c.lineWidth = 2.5;
    c.stroke(path);
    c.save();
    c.scale(0.9, 0.89);
    c.lineWidth = 1.4;
    c.strokeStyle = "#eee5ff99";
    c.stroke(path);
    c.clip();
    c.fillStyle = "#dacfff16";
    c.fillRect(-95, -100, 95, 210);
    c.restore();
    c.strokeStyle = "#fcfaff";
    c.lineWidth = 6;
    c.beginPath();
    c.arc(0, -14, 19, Math.PI, 2 * Math.PI);
    c.lineTo(19, 0);
    c.moveTo(-19, -14);
    c.lineTo(-19, 0);
    c.stroke();
    c.fillStyle = "#faf8ff";
    c.beginPath();
    c.roundRect(-30, -4, 60, 44, 9);
    c.fill();
    node(0, 15, 6, "#6431cf");
    c.fillStyle = "#6431cf";
    c.fillRect(-2.6, 15, 5.2, 12);
    c.restore();
    c.save();
    c.scale(1, 0.23);
    glow(0, 847, 378, "#a546ffaa");
    c.restore();
    let rim = c.createLinearGradient(-460, 0, 460, 0);
    ["#568bff00", "#7774ff", "#ffddff", "#ce67ff", "#994eff00"].forEach(
      (v, i) => rim.addColorStop(i / 4, v),
    );
    c.shadowColor = "#ac65ff";
    c.shadowBlur = 14 * s;
    line(
      Array.from({ length: 201 }, (_, i) => [
        5 * i - 500,
        194 + (i - 100) ** 2 * 0.008,
      ]),
      rim,
      3,
    );
    c.shadowBlur = 0;
  }
  function animate(t) {
    if (!visible || !canvas.isConnected) return;
    if (t - last > 46) {
      tick = t / 1000;
      last = t;
      draw();
    }
    if (!pref.still && !matchMedia("(prefers-reduced-motion: reduce)").matches)
      frame = requestAnimationFrame(animate);
  }
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    cancelAnimationFrame(frame);
    draw();
    if (visible) animate(performance.now());
  }).observe(canvas);
  new ResizeObserver(draw).observe(canvas);
  canvas.onpointermove = (e) => {
    x = e.offsetX / canvas.clientWidth - 0.5;
    y = e.offsetY / canvas.clientHeight - 0.5;
  };
}
