/**
 * Editor de texto de sldb sobre CodeMirror (contrato de editores, caso texto): muestra el
 * render canónico de un documento en segmentos, deja escribir solo dentro de sus fields de
 * texto editables (los literales del template no se tocan), marca las anclas sobre el texto
 * y, con Mod-Enter, propone el cambio por `onPropose` (la máquina de guardado lo aplica).
 */
import { useEffect, useRef } from "react";
import { EditorState, StateField, type Range } from "@codemirror/state";
import { Decoration, EditorView, WidgetType, keymap, type DecorationSet } from "@codemirror/view";
import type { DocumentSegments, ProposedChange } from "@sldb/surface-core/contract";
import { editableSpans, fieldChange, type EditableSpan, type TextAnchor } from "@sldb/surface-core/segment-edits";

export interface SegmentTextEditorProps {
  data: DocumentSegments;
  anchors?: TextAnchor[];
  onPropose(change: ProposedChange): void;
}

class AnchorLabel extends WidgetType {
  constructor(readonly label: string) {
    super();
  }
  eq(other: AnchorLabel) {
    return other.label === this.label;
  }
  toDOM() {
    const sup = document.createElement("sup");
    sup.className = "wb-seg-anchor-label";
    sup.textContent = this.label;
    return sup;
  }
}

/** Los fields editables como marcas que siguen al texto mientras se escribe. */
function fieldsField(spans: EditableSpan[]) {
  const marks = spans.map((s) =>
    Decoration.mark({ class: "wb-seg-field", inclusive: true, attributes: { "data-path": s.path }, path: s.path }).range(s.start, s.end),
  );
  return StateField.define<DecorationSet>({
    create: () => Decoration.set(marks, true),
    update: (value, tr) => value.map(tr.changes),
    provide: (field) => EditorView.decorations.from(field),
  });
}

function anchorDecorations(anchors: TextAnchor[], size: number): DecorationSet {
  const ranges: Range<Decoration>[] = anchors.flatMap((a) => {
    const end = Math.min(size, a.end);
    if (a.start < 0 || end <= a.start) return [];
    return [
      Decoration.mark({ class: "wb-seg-anchor", attributes: { title: a.label, "data-anchor": a.id } }).range(a.start, end),
      Decoration.widget({ widget: new AnchorLabel(a.label), side: 1 }).range(end),
    ];
  });
  return Decoration.set(ranges, true);
}

/** Cada field con el texto que tiene ahora en el editor. */
function editedFields(state: EditorState, fields: StateField<DecorationSet>) {
  const out: { path: string; text: string }[] = [];
  state.field(fields).between(0, state.doc.length, (from, to, deco) => {
    out.push({ path: deco.spec.path as string, text: state.sliceDoc(from, to) });
  });
  return out;
}

export function SegmentTextEditor({ data, anchors = [], onPropose }: SegmentTextEditorProps) {
  const host = useRef<HTMLDivElement>(null);
  const propose = useRef(onPropose);
  propose.current = onPropose;

  useEffect(() => {
    if (!host.current) return;
    const fields = fieldsField(editableSpans(data.segments));
    const inside = (state: EditorState, from: number, to: number) => {
      let ok = false;
      state.field(fields).between(from, to, (start, end) => {
        if (start <= from && to <= end) ok = true;
      });
      return ok;
    };
    const onlyFields = EditorState.changeFilter.of((tr) => {
      let ok = true;
      tr.changes.iterChangedRanges((from, to) => {
        if (!inside(tr.startState, from, to)) ok = false;
      });
      return ok;
    });
    const save = keymap.of([
      {
        key: "Mod-Enter",
        run: (view) => {
          const change = fieldChange(data, editedFields(view.state, fields));
          if (change) propose.current(change);
          return true;
        },
      },
    ]);
    const view = new EditorView({
      parent: host.current,
      state: EditorState.create({
        doc: data.text,
        extensions: [fields, onlyFields, save, EditorView.lineWrapping, EditorView.decorations.of(anchorDecorations(anchors, data.text.length))],
      }),
    });
    return () => view.destroy();
  }, [data, anchors]);

  return <div ref={host} className="wb-seg-editor" data-testid="segment-text-editor" />;
}
