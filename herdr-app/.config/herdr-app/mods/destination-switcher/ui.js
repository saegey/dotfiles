import {div, svg} from "gpui-kit";
import {h_flex, v_flex, Input, Scrollbar, v_virtual_list} from "gpui-base";

export const ROW_HEIGHT = 60;
export const FILTERS = ["all", "agent", "space"];
const FILTER_LABELS = {all: "All", agent: "Agents", space: "Spaces"};

export function searchBox(t, input) {
  return h_flex().h(42).flex_none().px(12).gap(10).items_center()
    .rounded(9).border_1().border_color(t.input).bg(t.background)
    .child(svg("mods/destination-switcher/search.svg").size(17).flex_none().text_color(t.muted))
    .child(Input.new(input).flex_1().h_full().text_size(14).text_color(t.foreground));
}

export function filters(t, current, counts, onSelect) {
  return h_flex().gap(5).items_center().children(FILTERS.map((filter) =>
    h_flex().id(`filter-${filter}`).h(26).px(9).gap(6).items_center().rounded(6).cursor_pointer()
      .bg(current === filter ? t.selected : "#00000000")
      .text_color(current === filter ? t.foreground : t.muted).text_size(11)
      .hover((style) => style.bg(t.hover))
      .on_click((_event, cx) => onSelect(filter, cx))
      .child(FILTER_LABELS[filter])
      .child(div().text_size(10).text_color(t.dim).child(String(counts[filter])))));
}

function rowView(t, row, selected) {
  const color = row.kind === "space" ? t.muted : t[row.status] || t.dim;
  return v_flex().h(ROW_HEIGHT).justify_center().px(4).child(
    h_flex().h(56).px(10).gap(10).items_center().rounded(7).cursor_pointer()
      .bg(selected ? t.selected : "#00000000").hover((style) => style.bg(t.hover))
      .child(div().w(3).h(25).rounded(2).flex_none().bg(row.current ? t.accent : "#00000000"))
      .child(div().w(16).flex_none().text_size(13).text_color(color).child(row.kind === "space" ? "▦" : "●"))
      .child(v_flex().flex_1().min_w(0).gap(3)
        .child(div().truncate().text_size(13).text_color(t.foreground).child(row.title))
        .child(div().truncate().text_size(11).text_color(t.muted).child(row.subtitle)))
      .child(v_flex().flex_none().items_end().gap(4)
        .child(div().text_size(10).text_color(color).child(row.statusLabel))
        .when(selected, (el) => el.child(div().text_size(10).text_color(t.dim).child("↵")))));
}

export function resultsView(t, {rows, selectedKey, scroll, onPick, onResize}) {
  return v_flex().id("switcher-list").relative().h(360).flex_1().min_h_0()
    .on_size_change((size, cx) => onResize(size.height, cx))
    .child(v_virtual_list("switcher-results", rows.length, ROW_HEIGHT, (i) => rows[i].key,
      (range) => rows.slice(range.start, range.end).map((row) => rowView(t, row, row.key === selectedKey)))
      .track_scroll(scroll).on_item_click((key) => onPick(key)).size_full())
    .child(Scrollbar.vertical("switcher-results").viewport_from_layout().absolute().inset_0());
}
