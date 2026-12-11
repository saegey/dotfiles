import {View, div} from "gpui-kit";
import {v_flex, h_flex} from "gpui-base";
import {spaces, theme, props, closeOverlay, checking, run, exec} from "herdr";
import {REVIEWS, reviewTab} from "./model.js";

export default class HunkMenu extends View {
  init(_props, cx) {
    // Capture the origin so a space switch cannot redirect a pending review.
    this.space = spaces().find(s => s.active);
    this.at = 0;
    this.busy = false;
    this.error = null;
    this.handle = cx.focus_handle();
    this.handle.focus();
  }

  dismiss() { closeOverlay(props()?.overlay); }

  pick(index, cx) {
    if (this.busy || checking() || !REVIEWS[index]) return;
    if (!spaces().some(s => s.id === this.space?.id)) {
      this.error = "Select an open space with a Git worktree.";
      cx.notify();
      return;
    }
    this.at = index;
    this.busy = true;
    this.error = null;
    cx.notify();
    cx.spawn(async cx => {
      try {
        const tab = await reviewTab(exec, this.space, REVIEWS[index].id);
        this.dismiss();
        run("tab.new", tab);
      } catch (error) {
        this.error = String(error.message || error);
        this.busy = false;
        cx.notify();
      }
    });
  }

  close() { this.handle?.release(); }

  render() {
    const t = theme();
    return v_flex().id("hunk-menu").track_focus(this.handle).size_full().p(10).gap(4).bg(t.popover)
      .text_size(12).text_color(t.foreground)
      .on_key_down((e, cx) => {
        if (e.key === "escape") this.dismiss();
        else if (e.modifiers.control || e.modifiers.platform || e.modifiers.alt) return;
        else if (["up", "k", "down", "j"].includes(e.key)) {
          if (!this.busy) this.at = (this.at + (e.key === "up" || e.key === "k" ? -1 : 1) + REVIEWS.length) % REVIEWS.length;
          cx.notify();
        } else if (e.key === "enter") this.pick(this.at, cx);
        else if (/^[1-6]$/.test(e.key)) this.pick(Number(e.key) - 1, cx);
        else return;
        cx.stop_propagation();
      })
      .child(h_flex().items_center().justify_between().px(8).py(4)
        .child(div().font_semibold().child("Review in Hunk"))
        .child(div().text_size(11).text_color(t.dim).child("⌘⇧G")))
      .child(div().px(8).pb(6).truncate().text_size(11).text_color(t.muted)
        .child(this.space ? `${this.space.machine ? this.space.machine + ": " : ""}${this.space.folder || this.space.name}` : "No space selected"))
      .children(REVIEWS.map((row, index) => h_flex().id(`hunk-${row.id}`).h(43).px(9).gap(10).flex_none().items_center().rounded(6)
        .when(index === this.at, el => el.bg(t.selected)).hover(s => s.bg(t.hover)).cursor_pointer()
        .accessibility_label(row.label).on_click((_e, cx) => this.pick(index, cx))
        .child(div().text_color(t.dim).child(String(index + 1)))
        .child(v_flex().gap(2).child(div().child(row.label))
          .child(div().text_size(10).text_color(t.muted).child(row.detail)))))
      .when(Boolean(this.error), el => el.child(div().px(8).py(4).text_size(11).text_color(t.blocked).child(this.error)))
      .child(div().flex_1())
      .child(div().px(8).py(5).text_size(10).text_color(t.dim)
        .child(this.busy ? "Opening Hunk…" : "↑ ↓ / J K select · Enter opens · 1–6 opens · Esc closes"));
  }
}
