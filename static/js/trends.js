// Compare only equivalent work. Different payload sizes, operations and run counts get separate series.
export function trends(container, rows) {
  const groups = new Map();
  for (const row of rows) {
    for (const m of row.metrics) {
      const key = [
        m.algorithm,
        m.operation,
        m.bytes + " B",
        m.runs + " runs",
      ].join(" · ");
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push({ ms: m.mean, time: row.created, id: row.id });
    }
  }
  container.replaceChildren();
  if (!groups.size) return;
  const section = document.createElement("article");
  section.className = "panel";
  section.innerHTML =
    '<h3>Benchmark trend</h3><label>Comparable measurements<select id="series"></select></label><div id="trend"></div>';
  container.append(section);
  const select = section.querySelector("select");
  for (let key of groups.keys()) select.add(new Option(key, key));
  select.onchange = () => {
    const values = groups
      .get(select.value)
      .slice()
      .sort((a, b) => a.id - b.id)
      .slice(-30);
    const target = section.querySelector("#trend");
    if (values.length < 2) {
      target.textContent =
        "Repeat this benchmark with the same settings to see a trend.";
      return;
    }
    const peak = Math.max(0.000001, ...values.map((x) => x.ms));
    const points = values.map(({ ms }, i) => [
      8 + (384 * i) / (values.length - 1),
      92 - (84 * ms) / peak,
    ]);
    target.innerHTML = `<p>Last ${values.length} matching samples, oldest first. Mean time from 0 to ${peak.toFixed(6)} ms.</p><svg viewBox="0 0 400 100" width="100%" role="img" aria-label="Mean milliseconds in chronological order"><polyline fill="none" stroke="currentColor" stroke-width="1.5" points="${points.map((p) => p.join(",")).join(" ")}"/>${points.map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="3" fill="var(--accent)"><title>${values[i].ms} ms</title></circle>`).join("")}</svg><details><summary>View times as text</summary>${values.map((x) => "<p>" + new Date(x.time * 1000).toLocaleString() + " · " + x.ms.toFixed(6) + " ms</p>").join("")}</details>`;
  };
  select.onchange();
}
