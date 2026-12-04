import {View, div} from "gpui-kit";
import {v_flex, h_flex, InputState, VirtualListScrollHandle} from "gpui-base";
import {spaces, agents, focused, theme, shared, setShared, checking, run, props, closeOverlay} from "herdr";
import {destinations, search, selection, remember, actionFor} from "./model.js";
import {searchBox, filters, resultsView, ROW_HEIGHT, FILTERS} from "./ui.js";

const RECENTS = "dotfiles.destination-switcher.recent";

export default class DestinationSwitcher extends View {
  init(_props, cx) {
    this.query = "";
    this.filter = "agent";
    this.recent = Array.isArray(shared(RECENTS)) ? shared(RECENTS) : [];
    this.selectedKey = null;
    this.at = 0;
    this.listHeight = 360;
    this.finished = false;
    this.handle = cx.focus_handle();
    this.scroll = VirtualListScrollHandle.new();
    this.input = InputState.new({placeholder: "Find a space or agent session…"});
    this.input.on("change", (_event, cx) => {
      this.query = this.input.value();
      this.resetSelection();
      cx.notify();
    });
    this.input.on("submit", () => this.pick(this.selectedKey));
    cx.bind_keys([
      {keystroke: "tab", action: "destination-switcher.next-filter", context: "DestinationSwitcher"},
      {keystroke: "shift-tab", action: "destination-switcher.prev-filter", context: "DestinationSwitcher"},
    ]);
    // Observe the origin on each opening, without a background focus watcher.
    if (!checking()) {
      const rows = this.allRows();
      const origin = rows.find((row) => row.kind === "agent" && row.current)
        || rows.find((row) => row.current);
      if (origin) this.saveRecent(origin.key, rows);
    }
    const rows = this.results();
    this.at = Math.max(0, rows.findIndex((row) => !row.current));
    this.selectedKey = rows[this.at]?.key ?? null;
    this.scroll.scroll_to_item(this.at);
    this.input.focus();
    if (!checking()) cx.timer.after(100, () => { if (!this.finished) this.input.focus(); });
  }

  allRows() { return destinations(spaces(), agents(), focused()); }
  results() { return search(this.allRows(), this.query, this.filter, this.recent); }

  saveRecent(key, rows) {
    this.recent = remember(this.recent, key, rows.map((row) => row.key));
    setShared(RECENTS, this.recent);
  }

  resetSelection() {
    const rows = this.results();
    this.at = 0;
    this.selectedKey = rows[0]?.key ?? null;
    if (rows.length) this.scroll.scroll_to_item(0);
  }

  selectFilter(filter, cx) {
    this.filter = filter;
    this.resetSelection();
    this.input.focus();
    cx.notify();
  }

  cycleFilter(delta, cx) {
    const at = (FILTERS.indexOf(this.filter) + delta + FILTERS.length) % FILTERS.length;
    this.selectFilter(FILTERS[at], cx);
  }

  move(delta, cx) {
    const rows = this.results();
    if (!rows.length) return;
    const at = selection(rows, this.selectedKey, this.at);
    this.at = (at + delta % rows.length + rows.length) % rows.length;
    this.selectedKey = rows[this.at].key;
    this.scroll.scroll_to_item(this.at);
    cx.notify();
  }

  dismiss() {
    this.finished = true;
    closeOverlay(props()?.overlay);
  }

  pick(key) {
    if (this.finished || checking()) return;
    // Resolve again: a row may have closed or moved since it was drawn.
    const rows = this.allRows();
    const row = rows.find((row) => row.key === key);
    if (!row) return;
    this.saveRecent(key, rows);
    const [command, args] = actionFor(row);
    this.dismiss();
    run(command, args);
  }

  onKey(event, cx) {
    const key = event.keystroke;
    if (event.key === "escape") this.dismiss();
    else if (event.key === "down" || key === "ctrl-n") this.move(1, cx);
    else if (event.key === "up" || key === "ctrl-p") this.move(-1, cx);
    else if (event.key === "pagedown" || event.key === "pageup") {
      const page = Math.max(1, Math.floor(this.listHeight / ROW_HEIGHT));
      this.move(event.key === "pagedown" ? page : -page, cx);
    } else return;
    cx.stop_propagation();
  }

  close() {
    this.finished = true;
    this.input?.release();
    this.scroll?.release();
    this.handle?.release();
  }

  render() {
    const t = theme();
    const rows = this.results();
    this.at = selection(rows, this.selectedKey, this.at);
    this.selectedKey = rows[this.at]?.key ?? null;
    const matching = search(this.allRows(), this.query, "all", this.recent);
    const counts = {all: matching.length, agent: matching.filter((row) => row.kind === "agent").length,
      space: matching.filter((row) => row.kind === "space").length};
    return v_flex().id("destination-switcher").key_context("DestinationSwitcher")
      .track_focus(this.handle).size_full().min_h_0().p(14).gap(10).bg(t.popover)
      .on_key_down((event, cx) => this.onKey(event, cx))
      .on_action("destination-switcher.next-filter", (_event, cx) => this.cycleFilter(1, cx))
      .on_action("destination-switcher.prev-filter", (_event, cx) => this.cycleFilter(-1, cx))
      .child(h_flex().items_center().justify_between()
        .child(div().text_size(13).font_semibold().text_color(t.foreground).child("Spaces & agents"))
        .child(div().id("switcher-dismiss").text_size(11).text_color(t.dim).cursor_pointer()
          .on_click(() => this.dismiss()).child("Esc")))
      .child(searchBox(t, this.input))
      .child(filters(t, this.filter, counts, (filter, cx) => this.selectFilter(filter, cx)))
      .child(rows.length ? resultsView(t, {
        rows, selectedKey: this.selectedKey, scroll: this.scroll, onPick: (key) => this.pick(key),
        onResize: (height, cx) => {
          if (height !== this.listHeight) { this.listHeight = height; cx.notify(); }
        },
      }) : div().flex_1().px(12).py(20).text_size(13).text_color(t.muted)
        .child(this.query ? "No matching spaces or agents. Try a repo, branch, or session title." : "No open destinations."))
      .child(h_flex().flex_none().justify_between().items_center().px(4)
        .child(div().text_size(10).text_color(t.dim).child("↑ ↓ Navigate   ↵ Open   Tab Filter"))
        .child(div().text_size(10).text_color(t.dim).child(this.query ? `${rows.length} matches` : "Needs input → finished → recent")));
  }
}
