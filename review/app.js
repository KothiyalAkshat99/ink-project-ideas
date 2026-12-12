"use strict";

const byId = (id) => document.getElementById(id);
const state = { ideas: [], selected: null, filter: "pending", loading: 0, saving: false };
const groups = {
  short: "Short plans", "long-horizon": "Long-horizon plans",
  greenfield: "Greenfield", shortlist: "Shortlist plans", new50: "New 50 ideas"
};
const labels = { pending: "Pending", accept: "Accepted", reject: "Rejected" };

function element(tag, content, className) {
  const node = document.createElement(tag);
  if (content !== undefined) node.textContent = content;
  if (className) node.className = className;
  return node;
}

async function api(path, options) {
  const response = await fetch(path, options);
  const value = await response.json();
  if (!response.ok) throw new Error(value.error || "Request failed.");
  return value;
}

function message(text, isError = false) {
  const node = byId("message");
  node.textContent = text;
  node.classList.toggle("error", isError);
}

function visibleIdeas() {
  const search = byId("search").value.trim().toLowerCase();
  return state.ideas.filter((idea) =>
    (state.filter === "all" || idea.status === state.filter) &&
    [idea.title, idea.id, idea.about, groups[idea.collection]].some(
      (text) => text.toLowerCase().includes(search)
    )
  );
}

function renderList() {
  const list = byId("ideas");
  list.replaceChildren();
  const counts = Object.fromEntries(Object.keys(labels).map((status) => [
    status, state.ideas.filter((idea) => idea.status === status).length
  ]));
  for (const button of byId("filters").querySelectorAll("button")) {
    const { status } = button.dataset;
    button.textContent = status === "all"
      ? `All ${state.ideas.length}`
      : `${labels[status]} ${counts[status]}`;
    button.setAttribute("aria-pressed", status === state.filter);
  }
  byId("progress").textContent =
    `${counts.accept + counts.reject} of ${state.ideas.length} reviewed`;
  for (const idea of visibleIdeas()) {
    const button = element("button", idea.title, "idea");
    button.append(element("span", groups[idea.collection], "muted"));
    button.type = "button";
    if (idea.id === state.selected) button.setAttribute("aria-current", "true");
    button.addEventListener("click", () => selectIdea(idea.id));
    list.append(button);
  }
  if (!list.children.length) {
    list.append(element("p", "No ideas match.", "muted placeholder"));
  }
}

function detailLine(parent, label, text) {
  const line = element("p");
  line.append(element("strong", label), document.createTextNode(" " + text));
  parent.append(line);
}

function renderCard(idea) {
  const article = byId("card");
  article.replaceChildren();
  const heading = element("header", undefined, "project-header");
  const identity = element("div");
  identity.append(
    element("p", `${groups[idea.collection]} · ${labels[idea.status]}`, "muted"),
    element("h2", idea.title)
  );
  const source = element("a", "Source idea");
  source.href = idea.source;
  source.target = "_blank";
  source.rel = "noopener noreferrer";
  identity.append(source);
  heading.append(identity);

  const actions = element("div", undefined, "actions");
  for (const [value, title] of [["accept", "Accept"], ["reject", "Reject"]]) {
    const button = element("button", title, value);
    button.disabled = idea.status === value || state.saving;
    button.addEventListener("click", () => saveDecision(idea, value, actions));
    actions.append(button);
  }
  heading.append(actions);
  article.append(heading, element("p", idea.about, "brief"));
  detailLine(article, "Persona", idea.persona);
  detailLine(article, "Starter", idea.stack.starter);
  detailLine(article, "Toolchain", `${idea.stack.language} · ${idea.stack.test}`);

  article.append(element("h3", "Milestones"));
  for (const [index, milestone] of idea.milestones.entries()) {
    const details = element("details");
    details.open = index === 0;
    const summary = element("summary");
    summary.append(
      element("span", `${index + 1}. ${milestone.theme}`),
      element("span", milestone.kind, "muted kind")
    );
    details.append(summary);
    const content = element("div", undefined, "milestone");
    content.append(element("p", milestone.intent));
    detailLine(content, "Fixture", milestone.fixtures);
    detailLine(content, "Expected check", milestone.check);
    const dependencies = idea.stack.dependencies?.[String(index + 1)];
    if (dependencies?.length) detailLine(content, "Dependencies", dependencies.join(", "));
    if (milestone.followups?.length) {
      const followups = element("details", undefined, "followups");
      followups.append(element("summary", "Follow-up options"));
      const list = element("ul");
      for (const turn of milestone.followups) {
        const item = element("li");
        detailLine(item, turn.when, turn.intent);
        detailLine(item, "Check", turn.check);
        list.append(item);
      }
      followups.append(list);
      content.append(followups);
    }
    details.append(content);
    article.append(details);
  }
}

async function selectIdea(id) {
  state.selected = id;
  renderList();
  const ticket = ++state.loading;
  byId("card").setAttribute("aria-busy", "true");
  byId("card").replaceChildren(element("p", id ? "Loading idea…" : "Select an idea to review.", "muted"));
  try {
    if (!id) return;
    const idea = await api("/api/ideas/" + encodeURIComponent(id));
    if (ticket !== state.loading) return;
    renderCard(idea);
    if (matchMedia("(max-width: 720px)").matches) byId("card").scrollIntoView();
  } catch (error) {
    if (ticket === state.loading) message(error.message, true);
  } finally {
    if (ticket === state.loading) byId("card").removeAttribute("aria-busy");
  }
}

async function saveDecision(idea, decision, actions) {
  if (state.saving) return;
  state.saving = true;
  for (const button of actions.children) button.disabled = true;
  const previous = visibleIdeas();
  const position = previous.findIndex((item) => item.id === idea.id);
  try {
    const result = await api("/api/decisions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: idea.id, decision })
    });
    const summary = state.ideas.find((item) => item.id === idea.id);
    summary.status = result.status;
    state.saving = false;
    message(`${labels[result.status]} ${idea.title}.`);
    if (state.selected === idea.id) {
      const remaining = visibleIdeas();
      const next = remaining.find((item) => item.id === idea.id) ||
        remaining[Math.min(position, remaining.length - 1)];
      await selectIdea(next?.id || null);
    } else {
      await selectIdea(state.selected);
    }
  } catch (error) {
    state.saving = false;
    message(error.message, true);
    if (state.selected === idea.id) renderCard(idea);
    else await selectIdea(state.selected);
  }
}

function showFiltered() {
  const visible = visibleIdeas();
  selectIdea(visible.find((idea) => idea.id === state.selected)?.id || visible[0]?.id || null);
}

byId("search").addEventListener("input", showFiltered);
byId("filters").addEventListener("click", (event) => {
  const status = event.target.dataset.status;
  if (!status) return;
  state.filter = status;
  showFiltered();
});

api("/api/ideas").then((ideas) => {
  state.ideas = ideas;
  showFiltered();
}).catch((error) => message(error.message, true));
