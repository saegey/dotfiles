// Pure navigation/search model. The view supplies live Herdr data; no file reads.
const text = (value) => typeof value === "string" ? value.trim() : "";
const fold = (value) => text(value).normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase();
const basename = (path) => text(path).replace(/[\\/]+$/, "").split(/[\\/]/).pop() || "";
const STATUS = { blocked: "Needs input", done: "Finished", working: "Working", idle: "Idle", unknown: "Unknown" };

function meaningfulTitle(value, agent) {
  const title = text(value);
  const plain = fold(title).replace(/^[^\p{L}\p{N}]+/u, "");
  const generic = [agent.program?.name, agent.program?.key, agent.app, "agent", "terminal", "shell"]
    .map(fold).map((s) => s.replace(/[-_]/g, " "));
  return title && !/^\d+$/.test(title) && !generic.includes(plain.replace(/[-_]/g, " ")) ? title : "";
}

export function destinations(spaces, agents, focus = {}) {
  const bySpace = new Map(spaces.map((space) => [space.id, space]));
  const rows = spaces.map((space) => ({
    key: `space:${space.id}`, kind: "space", target: space.id,
    title: text(space.name) || basename(space.folder) || "Space",
    subtitle: [space.branch, space.machine || "This computer"].filter(Boolean).join(" · "),
    status: null, statusLabel: "Space", current: focus?.space === space.id,
    fields: [space.name, basename(space.folder), space.branch, space.folder, space.machine, "space"],
  }));
  const seen = new Set();
  for (const agent of agents) {
    const space = bySpace.get(agent.space);
    if (!space || !text(agent.address) || seen.has(agent.address)) continue;
    seen.add(agent.address);
    const program = text(agent.program?.name) || text(agent.app) || "Agent";
    const title = [agent.title, agent.pane_name, agent.tab_name]
      .map((value) => meaningfulTitle(value, agent)).find(Boolean)
      || `${program} · tab ${agent.tab_index || 1}`;
    const tab = meaningfulTitle(agent.tab_name, agent);
    const context = [space.name, space.branch, tab && tab !== title ? tab : "",
      space.machine, program].filter(Boolean);
    rows.push({
      key: `agent:${agent.address}`, kind: "agent", target: agent.address,
      title, subtitle: [...new Set(context)].join(" · "), status: agent.status,
      statusLabel: STATUS[agent.status] || "Unknown",
      current: focus?.terminal === agent.address || focus?.agent === agent.address || agent.focused,
      fields: [title, agent.pane_name, agent.tab_name, space.name, basename(space.folder),
        space.branch, space.folder, space.machine, program, agent.app, agent.status,
        STATUS[agent.status], "agent"],
    });
  }
  return rows;
}

export function remember(recent, key, validKeys) {
  const valid = validKeys ? new Set(validKeys) : null;
  return [...new Set([key, ...(Array.isArray(recent) ? recent : [])])]
    .filter((item) => typeof item === "string" && (!valid || valid.has(item))).slice(0, 200);
}

function fuzzyScore(value, term) {
  const valueFolded = fold(value);
  if (!valueFolded) return -1;
  if (valueFolded === term) return 120;
  if (valueFolded.startsWith(term)) return 90;
  if (valueFolded.includes(term)) return 65;
  let at = 0, previous = -2, score = 0;
  for (const char of term) {
    const index = valueFolded.indexOf(char, at);
    if (index < 0) return -1;
    score += 1 + (index === previous + 1 ? 4 : 0)
      + (index === 0 || /[\s/\\_.-]/.test(valueFolded[index - 1]) ? 3 : 0);
    previous = index;
    at = index + 1;
  }
  return Math.min(55, score);
}

const attentionRank = (row) => row.kind === "agent" && row.status === "blocked" ? 0
  : row.kind === "agent" && row.status === "done" ? 1 : 2;

export function search(rows, query, filter = "all", recent = []) {
  const terms = fold(query).split(/\s+/).filter(Boolean);
  const recency = new Map((Array.isArray(recent) ? recent : []).map((key, index) => [key, index]));
  return rows.filter((row) => filter === "all" || row.kind === filter).map((row, index) => {
    let score = 0;
    for (const term of terms) {
      const best = Math.max(...row.fields.map((field, i) => {
        const match = fuzzyScore(field, term);
        return match < 0 ? -1 : match * (i === 0 ? 2 : 1);
      }));
      if (best < 0) return null;
      score += best;
    }
    return {row, index, score};
  }).filter(Boolean).sort((a, b) => b.score - a.score
    || attentionRank(a.row) - attentionRank(b.row)
    || (recency.get(a.row.key) ?? Infinity) - (recency.get(b.row.key) ?? Infinity)
    || Number(a.row.current) - Number(b.row.current)
    || a.index - b.index).map(({row}) => row);
}

export function selection(rows, key, previous = 0) {
  const found = rows.findIndex((row) => row.key === key);
  return found >= 0 ? found : Math.max(0, Math.min(previous, rows.length - 1));
}

export function actionFor(row) {
  return row.kind === "agent" ? ["agent.focus", {terminal: row.target}]
    : ["space.select", {id: row.target}];
}
