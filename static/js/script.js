import { trends } from "./trends.js";
import { teach } from "./lessons.js";
import { inventory } from "./inventory.js";
import { rounds } from "./rounds.js";
import { sky } from "./art.js";
const $ = (s) => document.querySelector(s),
  all = (s) => [...document.querySelectorAll(s)];
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const link = (n, t = n, c = "") =>
  `<a class="${c}" href="/dashboard#${encodeURIComponent(n)}">${t}</a>`;
const opts = (a, v) =>
  a
    .map((x) => `<option ${x == v ? "selected" : ""}>${esc(x)}</option>`)
    .join("");
const brand =
  '<a class="brand" href="/"><img width="35" src="/static/mark.svg" alt="">CryptoSphere</a>';
const theme = () =>
  `<select id="theme" aria-label="Theme">${opts(["dark", "light", "system"], pref.theme)}</select>`;
function save() {
  localStorage.setItem("sphere", JSON.stringify(pref));
  apply();
}
async function api(path, p, method = "POST") {
  let r = await fetch(
    "/api/" + path,
    p
      ? {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(p),
        }
      : {},
  );
  let v = await r.json();
  if (!r.ok) throw Error(v.error);
  return v;
}
function notice(s) {
  $("#toast").textContent = s;
  setTimeout(() => ($("#toast").textContent = ""), 3000);
}
const tools = await api("catalog"),
  groups = [...new Set(tools.map((t) => t.group))];
const items = (g) => tools.filter((t) => t.group === g);
const icons = [
  "Aa",
  "∿",
  "⬡",
  "#",
  "∑",
  "⇄",
  "◇",
  "∿",
  "✎",
  "⌘",
  "▣",
  "⚗",
  "▥",
];
const icon = (g) => "<i>" + icons[groups.indexOf(g)] + "</i>";
const pages = [
  "Overview",
  "Explorer",
  ...groups,
  "History",
  "Reports",
  "Course coverage",
  "Learning center",
  "Documentation",
  "Glossary",
  "Settings",
  "About",
  "Help",
];
const academic =
  "Muhammad Zain · FA-23/BSCS/530 · BS Computer Science · Department of Computer Science · Lahore Garrison University · Information Security Lab CC6306";
const launch = link("Overview", "Launch Dashboard →", "primary");
function explorer(g) {
  $("#explore").innerHTML =
    `<div class="row"><input id="filter" type="search" aria-label="Filter" placeholder="Find a tool…"><select aria-label="Category" id="group">${opts(["All categories", ...groups], g)}</select></div><div class="grid" id="results"></div>`;
  $("#explore").oninput = filter;
  function filter() {
    $("#results").innerHTML =
      tools
        .filter(
          (t) =>
            (!$("#group").selectedIndex || t.group === $("#group").value) &&
            (t.name + t.description)
              .toLowerCase()
              .includes($("#filter").value.toLowerCase()),
        )
        .map((t) =>
          link(
            t.name,
            `<small>${t.group}</small><h3>${t.name}</h3><p>${t.description}</p>${t.level}`,
            "panel",
          ),
        )
        .join("") || "No matches";
  }
  filter();
}
function landing() {
  $("#app").innerHTML =
    `<header>${brand}<nav><a href="https://github.com/ZAINI-CODE/cryptosphere">GitHub</a><a href="/">Home</a><a href="#features">Features</a><a href="#algorithms">Algorithms</a><a href="#how">How it works</a>${["Course coverage", "About", "Help", "Documentation"].map((x) => link(x)).join("")}</nav>${theme()}${launch}<button id="menu" aria-label="Menu">☰</button></header>
 <div class="hero"><a class="badge" href="#algorithms">●　Interactive cryptography lab　→</a><h1>Explore the science<br>of <em>digital security.</em></h1><p>Encrypt a message, trace the math and compare real performance.<br>Explore cryptography one experiment at a time.</p>
 ${launch} <a class="button" href="#algorithms">Explore algorithms</a><canvas></canvas></div>
 <main><section id="features"><small>Inside CryptoSphere</small><h2>From letters to chains of trust.</h2><div class="grid">${groups
   .map((g) =>
     link(
       g,
       icon(g) +
         "<h3>" +
         g +
         "</h3><p>" +
         items(g)
           .slice(0, 3)
           .map((t) => t.name)
           .join(" · ") +
         "</p>",
       "panel",
     ),
   )
   .join("")}</div></section>
 <section id="algorithms"><small>${tools.length} tools</small><h2>Choose an experiment.</h2><div id="explore"></div></section>
 <section id="how"><small>How it works</small><h2>Inside the dashboard</h2><p>Choose AES-GCM for confidentiality, SHA-256 for integrity or ECDSA for authenticity. Enter sample data, execute and inspect the results. Compare timings in Benchmark.</p><iframe loading="lazy" title="Live dashboard preview" src="/dashboard"></iframe></section>
 <section><h2>Built for the classroom.</h2><p>${academic}</p><p>Python · Flask · SQLite · JavaScript</p>${faq()}<br>${launch}</section>
 <footer>${brand}<a href="https://github.com/ZAINI-CODE/cryptosphere">GitHub repository ↗</a><p>© ${new Date().getFullYear()} · Based on Crypto Toolkit by Zhandos Timuruly · MIT</p>${link("Documentation")} · ${link("Help")} · ${link("About")}</footer></main>`;
  sky($("canvas"));
  explorer();
  $("#menu").onclick = () => $("nav").classList.toggle("open");
}
const bars = (rows) =>
  rows
    .map(
      ([k, v]) =>
        `<div class="bar">${k}<progress max="${Math.max(...rows.map((x) => x[1]), 0.000001)}" value="${v}"></progress>${+v.toFixed(5)}</div>`,
    )
    .join("");
function overview(rows) {
  let ok = rows.filter((r) => r.status === "Success").length,
    n = rows.length;
  let used = tools
    .map((t) => [t.name, rows.filter((r) => r.name === t.name)])
    .filter((x) => x[1].length)
    .sort((a, b) => b[1].length - a[1].length)
    .slice(0, 5);
  const mean = (a) => a.reduce((s, r) => s + r.ms, 0) / a.length;
  $("main").innerHTML =
    `<div class="panel welcome"><div><small>Lab overview</small><h1>Your cryptography lab</h1><p>Pick a tool to start, or browse the full catalog.</p>${link("Explorer", "Explore algorithms →", "primary")}</div><canvas></canvas></div>
 <div class="four">${[
   ["Available tools", tools.length],
   ["Operations", n],
   ["Succeeded / failed", ok + " / " + (n - ok)],
   ["Mean duration", n ? mean(rows).toFixed(3) + " ms" : "—"],
 ]
   .map(([k, v]) => `<div class="panel"><small>${k}</small><h2>${v}</h2></div>`)
   .join("")}</div>
 <h2>Quick access</h2><div class="four">${[
   ...new Set([
     tools.find((t) => t.name === pref.favorite)?.name || "AES-GCM",
     "SHA-256",
     "RSA-OAEP",
     "Benchmark",
     "AES-GCM",
   ]),
 ]
   .slice(0, 4)
   .map((x) =>
     link(
       x,
       icon(tools.find((t) => t.name === x).group) + "<h3>" + x + "</h3>",
       "panel",
     ),
   )
   .join("")}</div>
 <div class="split"><div class="panel"><h3>Recent operations</h3>${
   rows
     .slice(0, 5)
     .map((r) =>
       link(r.name, r.name + " · " + r.status + " · " + r.ms + " ms", "entry"),
     )
     .join("") ||
   "<p>No saved operations. Run a lab to see status and duration here.</p>"
 }${link("History", "View history →")}</div><div class="panel"><h3>Largest tool groups</h3>${bars(
   groups
     .map((g) => [g, items(g).length])
     .sort((a, b) => b[1] - a[1])
     .slice(0, 5),
 )}</div></div>
 ${n ? '<div class="split"><div class="panel">Most used' + bars(used.map(([k, a]) => [k, a.length])) + '</div><div class="panel">Mean time (ms)' + bars(used.map(([k, a]) => [k, mean(a)])) + "</div></div>" : ""}<p>Counts reflect retained operations. A successful run can return a mismatch.</p>`;
  sky($("canvas"));
}
async function route() {
  const n = decodeURIComponent(location.hash.slice(1)) || "Overview",
    t = tools.find((x) => x.name === n);
  document.body.classList.remove("open");
  document.title = n + " · CryptoSphere";
  $("#app").innerHTML =
    `<aside>${brand}${pages.map((x, i) => (({ 0: "<small>General</small>", 2: "<small>Laboratories</small>", 13: "<small>Analysis</small>", 17: "<small>Resources</small>" })[i] || "") + link(x, (groups.includes(x) ? icon(x) : "<i>◇</i>") + x, x === (t?.group || n) ? "active" : "")).join("")}</aside>
 <div class="stage"><header><button id="menu" aria-label="Menu">☰</button><span>${link("Overview", "Dashboard")} / ${esc(n)}</span><button id="search">⌕　Search</button>${theme()}${link("Settings", "⚙", "button")}</header><main><small>${t ? link(t.group) + " / " + t.level : "CryptoSphere"}</small><h1>${esc(n)}</h1><div id="content"></div></main></div>`;
  $("#menu").onclick = () =>
    document.body.classList.toggle(innerWidth <= 900 ? "open" : "collapsed");
  $("main").onclick = () => document.body.classList.remove("open");
  $("#search").onclick = search;
  bind();
  window.scrollTo(0, 0);
  if (t) lab(t);
  else if (groups.includes(n) || n === "Explorer") {
    $("#content").innerHTML = '<div id="explore"></div>';
    explorer(n);
  } else if (["Overview", "History", "Reports"].includes(n)) {
    const rows = await api("history?days=" + (pref.days || 30));
    if ((decodeURIComponent(location.hash.slice(1)) || "Overview") !== n)
      return;
    n === "Overview" ? overview(rows) : records(rows);
  } else resource(n);
}
function bind() {
  $("#theme").onchange = (e) => {
    pref.theme = e.target.value;
    save();
  };
}
function search() {
  let q = $("#query");
  q.value = "";
  q.oninput = () =>
    ($("#matches").innerHTML =
      [...pages, ...tools.map((x) => x.name)]
        .filter((n) => n.toLowerCase().includes(q.value.toLowerCase()))
        .map((x) => link(x, x, "entry"))
        .join("") || "No matches");
  q.oninput();
  $("dialog").showModal();
  q.focus();
  $("#matches").onclick = () => $("dialog").close();
}
document.onkeydown = (e) => {
  if (e.ctrlKey && e.key === "k") {
    e.preventDefault();
    search();
  }
  if (e.key === "Escape") document.body.classList.remove("open");
};
if (document.body.classList.contains("home")) {
  landing();
  bind();
} else {
  window.onhashchange = route;
  await route();
}
function download(s, file) {
  let a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([s]));
  a.download = file;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
function metrics(rows) {
  if (!rows?.length) return "";
  return (
    bars(rows.map((r) => [r.algorithm, r.mean])) +
    rows
      .map(
        (r) =>
          `<p>${r.algorithm} · ${r.runs} runs · ${r.bytes} B<br>Min / mean / median / max (ms)<br>${[r.minimum, r.mean, r.median, r.maximum].map((x) => x.toFixed(5)).join(" / ")}<br>${r.MiBs ? r.MiBs.toFixed(2) + " MiB/s" : ""} ${r.output ? " · " + r.output + " output bytes" : ""}</p><svg viewBox="0 0 200 44" width="200"><polyline stroke="currentColor" fill="none" points="${r.samples.map((v, i) => [(i * 198) / Math.max(1, r.runs - 1), 42 - (v / r.maximum) * 40].join(",")).join(" ")}"/><title>Samples (ms) ${r.samples.join(", ")}</title></svg>`,
      )
      .join("")
  );
}
function lab(t) {
  let { name, fields } = t;
  function field([k, v]) {
    if (k === "iterations" && name === "Benchmark") v = pref.runs || v;
    let label =
      {
        expected: "Expected hex (optional)",
        file: "File overrides text (max 256 KiB)",
        size: "Input bytes",
        salt: "Salt (hex)",
        days: "Validity days",
        share: "A share (%)",
      }[k] || k;
    let a = 'name="' + k + '" autocomplete="off"';
    let long =
      [
        "signature",
        "key",
        "chain",
        "text",
        "certificate",
        "authority",
        "csr",
        "crl",
      ].includes(k) || k.endsWith(" key");
    return `<div><label>${label}${Array.isArray(v) ? `<select ${a}>${opts(v)}</select>` : k === "file" ? `<input type="file" ${a}>` : long ? `<textarea ${a} rows="${k === "text" ? 4 : 2}">${esc(v)}</textarea>` : `<input ${a} value="${esc(v)}">`}</label>${long && k !== "text" ? `<button type="button" data-save="${k}">Save ${k}</button>` : ""}</div>`;
  }
  $("#content").innerHTML =
    `<p>${t.description}</p><div class="split"><form class="panel" id="lab"><h3>Parameters</h3>${Object.entries(fields).map(field).join("")}<button class="primary" id="run">Execute →</button> <button type="reset">Reset</button><p>Use fictional data only. The server processes inputs. Leaving clears the form.</p></form><div class="panel"><h3>Result</h3><div id="out" aria-live="polite">Run the operation to see timing and calculation steps.</div></div></div>${items(
      t.group,
    )
      .map((x) => link(x.name, x.name, "button"))
      .join("")}`;
  let f = $("#lab"),
    get = (k) => f.elements.namedItem(k),
    out = $("#out");
  const remember =
    name === "X.509" ? inventory(f, api, download, notice) : null;
  function visible() {
    let a = get("action")?.value;
    for (let k in fields) {
      let show = true;
      if (name === "X.509")
        show =
          k === "action" ||
          {
            "Create CA": [
              "kind",
              "subject",
              "days",
              "authority",
              "authority key",
            ],
            "Create intermediate": [
              "authority",
              "authority key",
              "subject",
              "kind",
              "days",
              "intermediate",
              "intermediate key",
            ],
            "Revoke intermediate": [
              "authority",
              "authority key",
              "intermediate",
              "root crl",
            ],
            "Self-sign": ["kind", "subject", "days", "leaf key", "certificate"],
            "Create CSR": ["kind", "subject", "csr", "leaf key"],
            Issue: [
              "authority",
              "intermediate",
              "intermediate key",
              "root crl",
              "authority key",
              "days",
              "csr",
              "certificate",
            ],
            Inspect: ["certificate"],
            Validate: [
              "authority",
              "intermediate",
              "root crl",
              "certificate",
              "crl",
            ],
            Revoke: [
              "authority",
              "intermediate",
              "intermediate key",
              "root crl",
              "authority key",
              "certificate",
              "crl",
            ],
          }[a].includes(k);
      else if (k === "scalar") show = a === "Multiply";
      else if (k === "second point") show = a === "Add";
      else if (k === "text") show = !["Generate keys", "Validate"].includes(a);
      else if (k === "index") show = a === "Edit";
      else if (k === "difficulty") show = a === "Mine";
      else if (k === "private key") show = !["Verify", "Encrypt"].includes(a);
      else if (k === "public key")
        show = name === "Lamport" || !["Sign", "Decrypt"].includes(a);
      else if (k === "signature") show = a !== "Generate keys";
      else if (k === "size") show = get("category").value !== "Key generation";
      get(k).parentElement.parentElement.hidden = !show;
    }
  }
  visible();
  f.onchange = visible;
  f.onreset = () => {
    out.textContent = "Ready";
    setTimeout(visible);
  };
  all("[data-save]").forEach(
    (b) =>
      (b.onclick = () => {
        let k = b.dataset.save,
          v = get(k).value;
        v
          ? download(v, k + (v.startsWith("-----") ? ".pem" : ".txt"))
          : notice("Generate a value first");
      }),
  );
  f.onsubmit = async (e) => {
    e.preventDefault();
    let run = $("#run");
    run.disabled = true;
    out.textContent = "Calculating…";
    try {
      let params = Object.fromEntries(new FormData(f));
      if (params.file) {
        let file = params.file;
        if (file.size > 262144 || (file.name && !file.size))
          throw Error("Select a nonempty file up to 256 KiB.");
        let s = "";
        for (let b of new Uint8Array(await file.arrayBuffer()))
          s += String.fromCharCode(b);
        params.file = btoa(s);
      }
      let r = await api("run", { name, params, save: !pref.private });
      if (!f.isConnected) return;
      for (let k in r.fill) get(k).value = r.fill[k];
      out.innerHTML = `<small>${r.ms} ms</small><pre>${esc(r.output)}</pre><button id="copy">Copy</button><button id="dl">Download</button>${["Encrypt", "Decrypt"].includes(params.action) ? '<button id="reuse">Use output</button>' : ""}${metrics(r.rows)}
 ${r.points ? `<svg viewBox="0 0 300 300" class="curve">${r.points.map(([x, y]) => `<circle cx="${10 + (x * 280) / r.modulus}" cy="${290 - (y * 280) / r.modulus}" fill="${r.selected?.join() === [x, y].join() ? "#39ccbd" : "currentColor"}" r="3"><title>${x}, ${y}</title></circle>`).join("")}</svg>` : ""}
 <h3>Calculation steps</h3><ol>${r.steps.map((s) => "<li>" + esc(s) + "</li>").join("")}</ol>`;
      if (remember)
        remember(r, params).catch(() => notice("Inventory unavailable"));
      if (r.frames) rounds(out, r);
      $("#copy").onclick = () =>
        navigator.clipboard
          .writeText(r.output)
          .then(() => notice("Copied"))
          .catch(() => notice("Copy manually"));
      $("#dl").onclick = () => download(r.output, "CryptoSphere.txt");
      if ($("#reuse"))
        $("#reuse").onclick = () => {
          get("text").value = r.output;
          get("action").value =
            params.action === "Encrypt" ? "Decrypt" : "Encrypt";
          visible();
        };
      if (!pref.still && !matchMedia("(prefers-reduced-motion:reduce)").matches)
        all("li").forEach((el, i) =>
          el.animate([{ opacity: 0 }, { opacity: 1 }], {
            duration: 200,
            delay: Math.min(i, 12) * (pref.speed || 50),
            fill: "backwards",
          }),
        );
    } catch (err) {
      out.textContent = err.message;
    } finally {
      run.disabled = false;
    }
  };
}
function records(rows) {
  $("#content").innerHTML =
    `<p>CryptoSphere · Retained metadata only. Successful execution can include a verification mismatch.</p><div class="row"><input id="term" placeholder="Search history" aria-label="Filter"><select id="status" aria-label="Status">${opts(["All", "Success", "Failed"])}</select><input type="date" id="date" aria-label="Date"><select id="sort" aria-label="Sort">${opts(["Newest", "Oldest", "Slowest"])}</select></div><button id="csv">Export CSV</button><button id="pdf">Print / Save PDF</button><button id="clear">Clear history</button><div id="trends"></div><div id="events"></div>`;
  let page = 0;
  async function remove(p) {
    records(await api("history", p, "DELETE"));
  }
  $("#clear").onclick = () =>
    confirm("Clear all saved operations?") && remove({ all: true });
  function show() {
    let a = rows.filter(
      (r) =>
        (r.name + r.operation)
          .toLowerCase()
          .includes($("#term").value.toLowerCase()) &&
        (!$("#status").selectedIndex || r.status === $("#status").value) &&
        (!$("#date").value ||
          new Date(r.created * 1000).toDateString() ===
            new Date($("#date").value + "T00:00:00").toDateString()),
    );
    if ($("#sort").selectedIndex === 1) a.reverse();
    if ($("#sort").selectedIndex === 2) a.sort((x, y) => y.ms - x.ms);
    trends($("#trends"), a);
    $("#events").innerHTML =
      a
        .map(
          (r, i) =>
            `<article class="panel ${Math.floor(i / 10) === page ? "" : "off"}"><b>${r.name} · ${r.operation}</b><p>${new Date(r.created * 1000).toLocaleString()} · ${r.bytes} B · ${r.ms} ms · ${r.status}</p>${metrics(r.metrics)}<button data-id="${r.id}">Delete</button></article>`,
        )
        .join("") +
      `${a.length ? "" : "No records"}<br><button id="prev" ${page ? "" : "disabled"}>Previous</button><button id="next" ${a.length > (page + 1) * 10 ? "" : "disabled"}>Next</button>`;
    $("#prev").onclick = () => {
      page--;
      show();
    };
    $("#next").onclick = () => {
      page++;
      show();
    };
    all("[data-id]").forEach(
      (b) => (b.onclick = () => remove({ id: +b.dataset.id })),
    );
    $("#pdf").onclick = () => window.print();
    $("#csv").onclick = () =>
      download(
        [
          "UTC,Tool,Operation,Status,Bytes,ms,Benchmark,Min,Mean,Median,Max,Runs,Output bytes,MiBs",
          ...a.flatMap((r) =>
            (r.metrics.length ? r.metrics : [{}]).map((m) =>
              [
                new Date(r.created * 1000).toISOString(),
                r.name,
                r.operation,
                r.status,
                r.bytes,
                r.ms,
                m.algorithm,
                m.minimum,
                m.mean,
                m.median,
                m.maximum,
                m.runs,
                m.output,
                m.MiBs,
              ].join(","),
            ),
          ),
        ].join("\n"),
        "CryptoSphere.csv",
      );
  }
  $(".row").oninput = () => {
    page = 0;
    show();
  };
  show();
}
function card(q, a) {
  return "<details><summary>" + q + "</summary><p>" + a + "</p></details>";
}
function faq() {
  return [
    [
      "Where do I start?",
      "Open " +
        link("Caesar") +
        ", execute the sample and select Use output to reverse it.",
    ],
    [
      "Can I use real secrets?",
      "Use fictional values only. Keys are sent to the server and PEM downloads are unencrypted.",
    ],
    [
      "Why does ciphertext change?",
      "Fresh keys and nonces change outputs. Keep the full Base64 ciphertext and hex key for " +
        link("AES-GCM") +
        ". Unauthenticated modes may fail silently with incorrect keys. ECB exposes repeated blocks.",
    ],
    [
      "How do I verify a file?",
      "Select the file in " +
        link("SHA-256") +
        " and paste a trusted hex digest into Expected.",
    ],
    [
      "How do I verify a signature?",
      "Generate keys in " +
        link("ECDSA") +
        ", sign, then verify. Edit the text and repeat verification.",
    ],
    [
      "How do I issue a certificate?",
      "In " +
        link("X.509") +
        " create a CA for 365 days. Create a CSR with a different subject. Issue for 30 days, validate, revoke and validate again.",
    ],
    [
      "How do I check a blockchain?",
      "Mine two records in " +
        link("Proof of work") +
        ", edit the first record and validate. Reset to start over.",
    ],
    [
      "How do I export measurements?",
      "Run " +
        link("Benchmark") +
        " with history enabled and filter " +
        link("Reports") +
        " by Benchmark. Choose CSV or Print.",
    ],
  ]
    .map((x) => card(...x))
    .join("");
}
function resource(n) {
  const box = $("#content");
  if (n === "About") {
    box.innerHTML =
      "<p>" +
      academic +
      '</p><p>Interactive Cryptographic Algorithm Visualization and Performance Analysis Platform</p><p>Connect formulas to practice through measured Python operations. The teaching models are unsuitable for confidential data.</p><p>Adapted from <a href="https://github.com/TasDos0101/crypto-toolkit">Crypto Toolkit</a> · © 2026 Zhandos Timuruly · MIT license</p>';
    return;
  }
  if (n === "Course coverage") {
    box.innerHTML =
      "<p>Available exercises by week. Links indicate partial coverage.</p>" +
      [
        "Python basics",
        "Collections and functions",
        "Classical",
        "Streams",
        "Block ciphers",
        "Hashing & HMAC",
        "Blockchain",
        "Midterm",
        "Key distribution",
        "Mathematics",
        "ElGamal",
        "Asymmetric",
        "Elliptic curves",
        "Signatures",
        "Certificates",
        "Final",
      ]
        .map(
          (g, i) =>
            '<article class="panel">Week ' +
            (i + 1) +
            " · " +
            g +
            "<p>" +
            (tools
              .filter(
                (t) => t.name === g || (t.group === g && t.name !== "ElGamal"),
              )
              .map((t) => link(t.name))
              .join(" · ") || "Outside interactive labs") +
            "</p></article>",
        )
        .join("");
    return;
  }
  if (n === "Settings") {
    box.innerHTML =
      "<p>Change appearance from the header. Shortening retention prunes older events on your next history or overview visit.</p>" +
      [
        [
          "favorite",
          "Preferred quick access",
          tools.map((t) => t.name),
          "AES-GCM",
        ],
        ["runs", "Benchmark runs", [1, 3, 5, 10, 25], 5],
        ["speed", "Step delay in ms", [25, 50, 100], 50],
        ["days", "Retention days", [1, 7, 30], 30],
      ]
        .map(
          ([id, title, a, v]) =>
            `<label>${title}<select id="${id}">${opts(a, pref[id] || v)}</select></label>`,
        )
        .join("") +
      ["still", "private"]
        .map(
          (id) =>
            `<label><input type="checkbox" id="${id}" ${pref[id] ? "checked" : ""}>${id === "still" ? "Reduce motion" : "Pause history"}</label>`,
        )
        .join("") +
      '<button id="reset">Reset preferences</button><button id="wipe">Clear history</button>';
    box.onchange = (e) => {
      let t = e.target;
      pref[t.id] = t.type === "checkbox" ? t.checked : t.value;
      save();
      notice("Saved");
    };
    $("#reset").onclick = () => {
      localStorage.removeItem("sphere");
      location.reload();
    };
    $("#wipe").onclick = async () => {
      if (confirm("Delete all history?")) {
        await api("history", { all: true }, "DELETE");
        notice("History cleared");
      }
    };
    return;
  }
  let docs = [
    [
      "Installation",
      "Python 3.10+ · pip install -r requirements.txt · python app.py · http://127.0.0.1:5000. On Windows run start.cmd after installation.",
    ],
    [
      "Architecture",
      "Waitress serves Flask and native JavaScript. GET /health checks SQLite. GET /api/catalog returns schemas.",
    ],
    [
      "Operations",
      'POST /api/run with application/json and {"name":"Caesar","params":{"text":"ABC","key":"3"},"save":false}. Read output DEF, steps, fill and ms. Use strings and Base64 files. Errors include 400 invalid input, 403 wrong origin or format, 413 too large and 429 busy.',
    ],
    [
      "Storage",
      'GET /api/history lists cookie-scoped metadata. DELETE /api/history accepts {"id":1} or {"all":true}. Up to 500 events. Activity prunes records older than 30 days.',
    ],
    [
      "Deployment",
      "Set SECRET_KEY, DATABASE_PATH and PORT. Use HTTPS_ONLY=1 behind TLS. See README for limitations.",
    ],
    [
      "References",
      "FIPS 197 for AES, FIPS 180-4 for SHA-2, RFC 8017 for RSA and RFC 5280 for certificate validation. This lab checks a teaching root with up to one intermediate.",
    ],
  ];
  let terms = [
    ["Confidentiality", "Restrict reading to authorized parties."],
    ["Integrity", "Check data against a trusted reference."],
    [
      "Availability",
      "Keep services usable through backups and workload limits.",
    ],
    ["Authentication", "Verify identity before assigning permissions."],
    [
      "Authorization",
      "Grant the minimum rights required by a role. Linux mode 640 grants owner read/write and group read.",
    ],
    [
      "Network defense",
      "Restrict inbound services with a firewall. Compare authorized Wireshark captures with intrusion alerts.",
    ],
    [
      "System hardening",
      "Review dependencies, patch vulnerabilities and use OWASP Top 10 for web risk reviews. Isolate hosts suspected of malware.",
    ],
    [
      "Plaintext and ciphertext",
      "Encryption converts original bytes to protected bytes. Decryption reverses it with the appropriate key.",
    ],
    ["Symmetric encryption", "Both parties share a secret. " + link("AES-GCM")],
    [
      "Asymmetric encryption",
      "A public key encrypts and a private key decrypts. " + link("RSA-OAEP"),
    ],
    [
      "Nonce and initialization vector",
      "A nonce must be unique under a key. CBC requires unpredictable IVs.",
    ],
    [
      "Salt",
      "Fresh public bytes separate password derivations. " + link("PBKDF2"),
    ],
    [
      "Hash and HMAC",
      "Hashes are one-way digests. HMAC authenticates bytes with a shared secret. Avoid MD5 and SHA-1 for collision-sensitive uses.",
    ],
    [
      "Digital signature",
      "Sign with a private key and verify with a trusted public key. Evidence of origin depends on key custody.",
    ],
    [
      "Certificate authority",
      "An issuer binds names to keys. Revocation withdraws trust before expiry.",
    ],
    [
      "Blockchain",
      "Proof of work searches for a nonce meeting a target. Consensus determines which history participants accept.",
    ],
    ["Modular arithmetic", "Use remainders. 17 + 9 ≡ 3 mod 23."],
    [
      "Elliptic curve",
      "A nonsingular cubic with a point addition rule. " + link("Finite field"),
    ],
    [
      "Cryptographic randomness",
      "Use operating system randomness for unpredictable key bytes.",
    ],
  ];
  box.innerHTML =
    '<input type="search" id="find" aria-label="Filter resources" placeholder="Search articles…">' +
    (n === "Help"
      ? faq()
      : (n === "Documentation" ? docs : terms)
          .map((x) => card(...x))
          .join("")) +
    (n === "Learning center"
      ? tools
          .map((t) =>
            card(t.group + " · " + t.name, t.description + " " + link(t.name)),
          )
          .join("")
      : "");
  if (n === "Learning center") teach(box, link, card);
  $("#find").oninput = (e) =>
    all("details").forEach(
      (d) =>
        (d.hidden = !d.textContent
          .toLowerCase()
          .includes(e.target.value.toLowerCase())),
    );
}
