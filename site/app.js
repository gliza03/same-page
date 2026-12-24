"use strict";

const TEXT = {
  en: {
    other: "Español",
    headline: "Does the Spanish page say the same thing?",
    lede: "People rely on government pages to file immigration forms correctly. This site compares the English and Spanish versions of each USCIS form page and shows where the dates, dollar amounts, phone numbers, form numbers and time limits differ.",
    statPages: "page pairs compared",
    statIssues: "possible mismatches",
    statClean: "pairs with no mismatch found",
    statDate: "last checked",
    issuesTitle: "Possible mismatches",
    issuesNote: "Software found these. Unless one is marked as checked by a person, treat it as a lead and open both pages before relying on it.",
    filters: { all: "All", changed: "Different value", missing_in_spanish: "Missing in Spanish", only_in_spanish: "Only in Spanish", date_format: "Confusing date format" },
    explain: {
      changed: "The two pages give a different value in the same place.",
      missing_in_spanish: "The highlighted fact was not found anywhere on the Spanish page.",
      only_in_spanish: "The highlighted fact was not found anywhere on the English page.",
      date_format: "The Spanish page writes the day first here. USCIS form dates put the month first.",
    },
    review: { real: "Checked by a person: real mismatch", false_alarm: "Checked by a person: false alarm" },
    english: "English page", spanish: "Spanish page", section: "Section",
    notFound: "Not found on this page.", beside: "Not found on this page. The matching paragraph says:", open: "Open the page",
    scoreTitle: "How much does it catch?",
    scoreText: (s) => `I changed ${s.planted} random numbers in real Spanish pages, one at a time. The checker noticed ${s.caught} of them (${Math.round((100 * s.caught) / s.planted)}%).`,
    scoreNote: "The test changes numbers of every kind, including ones the checker cannot see yet: street addresses, and form numbers on pages whose layouts differ. It does not measure changes in wording.",
    kind: "Kind of number", caught: "Caught", planted: "Planted",
    kinds: {},
    pagesTitle: "Every page compared",
    form: "Form", updatedEn: "English updated", updatedEs: "Spanish updated", mismatches: "Possible mismatches",
    disclaimer: "This is an independent student project. It is not affiliated with USCIS and is not legal advice. Page text is from uscis.gov and may have changed since the last check.",
    failed: "The results could not be loaded. Please reload the page.",
  },
  es: {
    other: "English",
    headline: "¿Dice lo mismo la página en español?",
    lede: "Muchas personas dependen de las páginas del gobierno para presentar bien sus formularios de inmigración. Este sitio compara las versiones en inglés y en español de cada página de formulario de USCIS y muestra dónde difieren las fechas, los montos, los teléfonos, los números de formulario y los plazos.",
    statPages: "pares de páginas comparados",
    statIssues: "posibles diferencias",
    statClean: "pares sin diferencias encontradas",
    statDate: "última revisión",
    issuesTitle: "Posibles diferencias",
    issuesNote: "Las encontró un programa. Si una diferencia no indica que la revisó una persona, tómela como una pista y abra ambas páginas antes de confiar en ella.",
    filters: { all: "Todas", changed: "Valor diferente", missing_in_spanish: "Falta en español", only_in_spanish: "Solo en español", date_format: "Formato de fecha confuso" },
    explain: {
      changed: "Las dos páginas indican un valor diferente en el mismo lugar.",
      missing_in_spanish: "El dato resaltado no aparece en ninguna parte de la página en español.",
      only_in_spanish: "El dato resaltado no aparece en ninguna parte de la página en inglés.",
      date_format: "Aquí la página en español escribe primero el día. Las fechas de los formularios de USCIS llevan primero el mes.",
    },
    review: { real: "Revisada por una persona: diferencia real", false_alarm: "Revisada por una persona: falsa alarma" },
    english: "Página en inglés", spanish: "Página en español", section: "Sección",
    notFound: "No se encontró en esta página.", beside: "No se encontró en esta página. El párrafo correspondiente dice:", open: "Abrir la página",
    scoreTitle: "¿Cuánto detecta?",
    scoreText: (s) => `Cambié ${s.planted} números al azar en páginas reales en español, uno a la vez. El programa detectó ${s.caught} (${Math.round((100 * s.caught) / s.planted)}%).`,
    scoreNote: "La prueba cambia números de todo tipo, incluso algunos que el programa todavía no puede ver: direcciones, y números de formulario en páginas con estructuras distintas. No mide cambios de redacción.",
    kind: "Tipo de número", caught: "Detectados", planted: "Cambiados",
    kinds: { "form number": "número de formulario", "numeric date": "fecha en números", "written date": "fecha escrita", "dollar amount": "monto en dólares", "time limit or age": "plazo o edad", "other number": "otro número" },
    pagesTitle: "Todas las páginas comparadas",
    form: "Formulario", updatedEn: "Inglés actualizado", updatedEs: "Español actualizado", mismatches: "Posibles diferencias",
    disclaimer: "Este es un proyecto estudiantil independiente. No está afiliado a USCIS y no es asesoría legal. El texto proviene de uscis.gov y puede haber cambiado desde la última revisión.",
    failed: "No se pudieron cargar los resultados. Vuelva a cargar la página.",
  },
};

const state = { language: "en", filter: "all", data: null, score: null };
const $ = (id) => document.getElementById(id);

// Page text comes from another site, so it is only ever added as text, never as HTML.
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function highlight(text, raws) {
  const nodes = [];
  let rest = text;
  while (rest) {
    const hits = raws.map((raw) => [rest.indexOf(raw), raw]).filter(([at]) => at >= 0);
    if (!hits.length) break;
    const [at, raw] = hits.sort((a, b) => a[0] - b[0] || b[1].length - a[1].length)[0];
    nodes.push(rest.slice(0, at), el("mark", {}, raw));
    rest = rest.slice(at + raw.length);
  }
  return [...nodes, rest];
}

function side(t, language, found, beside, url) {
  const name = language === "en" ? t.english : t.spanish;
  const box = el("div", { className: `side ${language}` }, el("h4", {}, name));
  if (found) {
    box.append(el("blockquote", { lang: language }, ...highlight(found.context, found.raws)));
    box.append(el("p", { className: "none" }, `${t.section}: `, el("span", { lang: language }, found.section)));
  } else {
    box.append(el("p", { className: "none" }, beside ? t.beside : t.notFound));
    if (beside) box.append(el("blockquote", { lang: language }, beside));
  }
  box.append(el("a", { href: url, target: "_blank", rel: "noopener" }, t.open));
  return box;
}

function issueCard(t, issue, page) {
  const header = el("header", {}, el("h3", {}, state.language === "es" ? page.title_es : page.title), el("p", {}, t.explain[issue.type]));
  if (issue.review) header.append(el("p", { className: "review" }, t.review[issue.review]));
  return el("article", { className: "issue", id: issue.id }, header,
    el("div", { className: "sides" }, side(t, "en", issue.english, issue.beside, page.url_en), side(t, "es", issue.spanish, issue.beside, page.url_es)));
}

function row(tag, cells, numeric = []) {
  return el("tr", {}, ...cells.map((cell, i) => el(tag, { className: numeric.includes(i) ? "n" : "" }, cell)));
}

function render() {
  const t = TEXT[state.language];
  const { pages, issues, checked_at } = state.data;
  document.documentElement.lang = state.language;
  document.querySelectorAll("[data-t]").forEach((node) => { node.textContent = t[node.dataset.t]; });
  $("language").textContent = t.other;
  $("language").lang = state.language === "en" ? "es" : "en";

  const date = new Date(checked_at).toLocaleDateString(state.language, { dateStyle: "medium", timeZone: "UTC" });
  const stats = [[pages.length, t.statPages], [issues.length, t.statIssues], [pages.filter((p) => !p.issues).length, t.statClean], [date, t.statDate]];
  $("stats").replaceChildren(...stats.map(([value, label]) => el("div", {}, el("dt", {}, label), el("dd", {}, String(value)))));

  $("filters").setAttribute("aria-label", t.issuesTitle);
  $("filters").replaceChildren(...Object.entries(t.filters).flatMap(([type, label]) => {
    const count = issues.filter((i) => type === "all" || i.type === type).length;
    if (!count) return [];
    const button = el("button", { type: "button" }, `${label} (${count})`);
    button.dataset.type = type;
    button.setAttribute("aria-pressed", String(state.filter === type));
    button.addEventListener("click", () => { state.filter = type; render(); $("filters").querySelector(`[data-type="${type}"]`).focus(); });
    return [button];
  }));

  const bySlug = Object.fromEntries(pages.map((p) => [p.slug, p]));
  $("issues").replaceChildren(...issues.filter((i) => state.filter === "all" || i.type === state.filter).map((i) => issueCard(t, i, bySlug[i.slug])));

  $("score-text").textContent = t.scoreText(state.score);
  $("score").replaceChildren(row("th", [t.kind, t.caught, t.planted], [1, 2]),
    ...Object.entries(state.score.by_kind).map(([kind, s]) => row("td", [t.kinds[kind] || kind, String(s.caught), String(s.planted)], [1, 2])));

  $("pages").replaceChildren(row("th", [t.form, t.updatedEn, t.updatedEs, t.mismatches], [3]),
    ...pages.map((p) => row("td", [state.language === "es" ? p.title_es : p.title,
      el("a", { href: p.url_en }, p.reviewed_en || "–"), el("a", { href: p.url_es }, p.reviewed_es || "–"), String(p.issues)], [3])));
}

$("language").addEventListener("click", () => {
  state.language = state.language === "en" ? "es" : "en";
  render();
});

async function load(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
}

Promise.all([load("data.json"), load("score.json")])
  .then(([data, score]) => { Object.assign(state, { data, score }); render(); })
  .catch((error) => { console.error(error); document.querySelector("h1").textContent = TEXT.en.failed; });
