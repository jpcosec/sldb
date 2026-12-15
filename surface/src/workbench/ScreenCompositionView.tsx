/**
 * Pantalla compuesta desde un documento del store: lee la composición sembrada por un paquete
 * (`core/screen-composition`) y monta, sin código por paquete, los editores que nombra.
 * Las categorías son el índice (cada ítem selecciona su diagrama, con su rótulo corto y sus
 * etiquetas como badges, y el índice se puede filtrar por etiqueta) y cada panel monta la vista
 * de surface que declara: `diagram` (editor de grafo) o `source` (editor de texto), este
 * último ligado al nodo seleccionado en el grafo cuando su `binds_to` es `selected_node`.
 * El ítem seleccionado muestra su descripción, sus notas, sus etiquetas y los átomos ligados
 * a su spec o a su nodo. Un ítem sin spec, solo con `src` (imagen, mmd o puml), se muestra
 * en línea y solo para lectura, con el aviso de que no se edita: no monta los editores.
 */
import React, { useEffect, useMemo, useState } from "react";
import type { SldbClient } from "@sldb/surface-core/client";
import type { Edge, GraphDocument } from "@sldb/surface-core/contract";
import type { ScreenComposition, ScreenCompositionItem } from "@sldb/surface-core/screen-composition";
import { atomsLinkedToItem } from "@sldb/surface-core/screen-composition";
import { Spec2VizInspectorView } from "./Spec2VizInspectorView";
import { SourceAnchoringView, bareId } from "./SourceAnchoringView";

export interface ScreenCompositionViewProps {
  client: SldbClient;
  composition: ScreenComposition;
  documents: GraphDocument[];
  onNavigateToDoc: (docId: string) => void;
  onNavigateToSource: (sourceDocId: string) => void;
  onDocumentsMutated?: () => void;
}

const IMAGE_SRC = /\.(png|jpe?g|gif|svg|webp)(\?.*)?$/i;
const SRC_TEXT_FIELDS = ["body", "content", "text", "markdown", "diagram", "diagram_source", "mmd", "puml"];

function srcTextOf(payload: Record<string, unknown> | undefined, src: string): string {
  for (const field of SRC_TEXT_FIELDS) {
    const value = payload?.[field];
    if (typeof value === "string" && value.trim() && value.trim() !== src) return value;
  }
  return "";
}

/** Vista en línea sin spec: imagen tal cual, o el texto mmd/puml del documento de `src`, solo lectura. */
function SrcOnlyView({ client, item, documents }: { client: SldbClient; item: ScreenCompositionItem; documents: GraphDocument[] }) {
  const doc = documents.find((d) => d.id === bareId(item.id) || d.id === bareId(item.src) || d.path === item.src);
  const initial = /\n/.test(item.src) ? item.src : srcTextOf(doc?.payload, item.src);
  const [text, setText] = useState(initial);
  const isImage = IMAGE_SRC.test(item.src.trim());
  useEffect(() => {
    setText(initial);
    if (isImage || initial) return;
    let cancelled = false;
    const load = async () => {
      for (const id of [item.id, item.src]) {
        try {
          const found = srcTextOf((await client.document(bareId(id))).payload, item.src);
          if (found && !cancelled) return setText(found);
        } catch {
          /* sin documento que traiga el texto: se muestra la ruta tal cual */
        }
      }
    };
    void load();
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [client, item.id, item.src, isImage]);
  return (
    <div data-testid="screen-composition-src-view">
      <p role="note" data-testid="screen-composition-src-readonly">
        Vista solo de lectura: no tiene spec editable; se muestra en línea tal como está en «src» y no se edita desde aquí.
      </p>
      {isImage ? (
        <img data-testid="screen-composition-src-image" src={item.src} alt={item.title} style={{ maxWidth: "100%" }} />
      ) : (
        <pre data-testid="screen-composition-src-text" style={{ whiteSpace: "pre-wrap" }}>{text || item.src}</pre>
      )}
    </div>
  );
}

function TagBadges({ tags, testId }: { tags: string[]; testId: string }) {
  return (
    <>
      {tags.map((tag) => (
        <span key={tag} data-testid={testId} data-tag={tag} style={{ border: "1px solid", borderRadius: 999, padding: "0 6px", marginRight: 4, fontSize: 11 }}>
          {tag}
        </span>
      ))}
    </>
  );
}

export const ScreenCompositionView: React.FC<ScreenCompositionViewProps> = ({
  client,
  composition,
  documents,
  onNavigateToDoc,
  onNavigateToSource,
  onDocumentsMutated,
}) => {
  const [selectedItemId, setSelectedItemId] = useState<string | null>(
    composition.categories[0]?.items[0]?.id ?? null,
  );
  const [selectedNodeDoc, setSelectedNodeDoc] = useState<string | null>(null);
  const [sourceOverride, setSourceOverride] = useState<string | null>(null);
  const [tagFilter, setTagFilter] = useState("");
  const [itemEdges, setItemEdges] = useState<Edge[]>([]);

  const selectedItem = useMemo(
    () => composition.categories.flatMap((c) => c.items).find((i) => i.id === selectedItemId) ?? null,
    [composition, selectedItemId],
  );
  const srcOnly = Boolean(
    selectedItem?.src && !documents.some((d) => d.model_name === "SpecDoc" && d.id === bareId(selectedItem.id)),
  );
  const allTags = useMemo(
    () => [...new Set(composition.categories.flatMap((c) => c.items.flatMap((i) => i.tags)))].sort(),
    [composition],
  );
  const visibleCategories = useMemo(
    () =>
      composition.categories
        .map((c) => ({ ...c, items: tagFilter ? c.items.filter((i) => i.tags.includes(tagFilter)) : c.items }))
        .filter((c) => c.items.length > 0),
    [composition, tagFilter],
  );

  useEffect(() => {
    if (!selectedItemId || typeof client.getEdges !== "function") return;
    let cancelled = false;
    const gids = [`SpecDoc:${bareId(selectedItemId)}`, ...(selectedNodeDoc ? [selectedNodeDoc.includes(":") ? selectedNodeDoc : `SpecNodeDoc:${bareId(selectedNodeDoc)}`] : [])];
    Promise.all(gids.map(async (gid) => { try { return await client.getEdges(gid); } catch { return []; } }))
      .then((lists) => {
        if (cancelled) return;
        const seen = new Set<string>();
        setItemEdges(lists.flat().filter((e) => { const k = `${e.source}|${e.target}|${e.type}`; return seen.has(k) ? false : (seen.add(k), true); }));
      });
    return () => { cancelled = true; };
  }, [client, selectedItemId, selectedNodeDoc]);

  const atoms = useMemo(
    () => (selectedItemId ? atomsLinkedToItem(selectedItemId, selectedNodeDoc, documents, itemEdges) : []),
    [selectedItemId, selectedNodeDoc, documents, itemEdges],
  );

  const selectItem = (itemId: string) => {
    setSelectedItemId(itemId);
    setSelectedNodeDoc(null);
    setSourceOverride(null);
  };

  return (
    <div data-testid="screen-composition-view">
      <header style={{ padding: "12px 16px 0" }}>
        <h1 style={{ margin: 0 }}>{composition.title || "Composición de pantalla"}</h1>
        {composition.description && <p style={{ margin: "4px 0 0" }}>{composition.description}</p>}
      </header>

      {allTags.length > 0 && (
        <label style={{ padding: "12px 16px 0", display: "block" }}>
          Etiqueta{" "}
          <select aria-label="Filtrar por etiqueta" data-testid="screen-composition-tag-filter" value={tagFilter} onChange={(e) => setTagFilter(e.target.value)}>
            <option value="">Todas las etiquetas</option>
            {allTags.map((tag) => <option key={tag} value={tag}>{tag}</option>)}
          </select>
        </label>
      )}

      <nav aria-label="Categorías de la composición" style={{ padding: "12px 16px", display: "flex", gap: 16, flexWrap: "wrap" }}>
        {visibleCategories.map((category) => (
          <section key={category.name} aria-label={category.name}>
            <h2 style={{ margin: "0 0 6px", fontSize: 13 }}>{category.name}</h2>
            <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
              {category.items.map((item) => (
                <li key={item.id}>
                  <button
                    type="button"
                    data-testid="screen-composition-item"
                    data-item-id={item.id}
                    title={item.title}
                    aria-pressed={selectedItemId === item.id}
                    onClick={() => selectItem(item.id)}
                  >
                    {item.label || item.title}
                  </button>
                  <TagBadges tags={item.tags} testId="screen-composition-index-tag" />
                </li>
              ))}
            </ul>
          </section>
        ))}
      </nav>

      {selectedItem && (
        <section aria-label="Ítem seleccionado" data-testid="screen-composition-item-detail" style={{ padding: "0 16px 12px" }}>
          <h2 style={{ margin: "0 0 4px", fontSize: 16 }}>{selectedItem.title}</h2>
          {selectedItem.label && selectedItem.label !== selectedItem.title && (
            <p data-testid="screen-composition-item-label" style={{ margin: "0 0 4px" }}>{selectedItem.label}</p>
          )}
          {selectedItem.description && (
            <p data-testid="screen-composition-item-description" style={{ margin: "4px 0 0" }}>{selectedItem.description}</p>
          )}
          {selectedItem.notes && (
            <div>
              <h3 style={{ margin: "8px 0 2px", fontSize: 13 }}>Notas</h3>
              <p data-testid="screen-composition-item-notes" style={{ margin: 0, whiteSpace: "pre-line" }}>{selectedItem.notes}</p>
            </div>
          )}
          {selectedItem.tags.length > 0 && (
            <p style={{ margin: "8px 0 0" }}><TagBadges tags={selectedItem.tags} testId="screen-composition-tag" /></p>
          )}
          {srcOnly && <SrcOnlyView client={client} item={selectedItem} documents={documents} />}
          <div data-testid="screen-composition-atoms">
            <h3 style={{ margin: "10px 0 4px", fontSize: 13 }}>Átomos ligados</h3>
            {atoms.length === 0 ? (
              <p style={{ margin: 0 }}>Sin átomos ligados a este ítem.</p>
            ) : (
              <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
                {atoms.map((atom) => {
                  const p = atom.payload ?? {};
                  const text = [p.text, p.quote, p.title].find((v) => typeof v === "string" && v.trim()) ?? "";
                  return (
                    <li key={atom.id} data-testid="screen-composition-atom" data-atom-id={atom.id}>
                      <button type="button" onClick={() => onNavigateToDoc(atom.id)}>
                        {String(p.title ?? atom.id)}
                      </button>{" "}
                      {typeof p.kind === "string" && <span>· {p.kind}</span>}{" "}
                      {typeof p.status === "string" && <span>· {p.status}</span>}
                      {typeof text === "string" && text && text !== String(p.title) && <span>: «{text}»</span>}
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        </section>
      )}

      {composition.panels.map((panel, i) => {
        if (srcOnly) return null;
        if (panel.view === "diagram") {
          return (
            <section key={`${panel.field}-${i}`} aria-label={`Panel ${panel.view}`} data-testid="screen-composition-panel-diagram">
              <Spec2VizInspectorView
                client={client}
                documents={documents}
                activeSpecId={selectedItemId}
                activeNodeDoc={selectedNodeDoc}
                onSelectSpec={(specId) => setSelectedItemId(specId)}
                onSelectNode={setSelectedNodeDoc}
                onNavigateToDoc={onNavigateToDoc}
                onNavigateToSource={onNavigateToSource}
              />
            </section>
          );
        }
        if (panel.view === "source") {
          const boundSource =
            panel.binds_to === "selected_node" && selectedNodeDoc ? bareId(selectedNodeDoc) : null;
          return (
            <section key={`${panel.field}-${i}`} aria-label={`Panel ${panel.view}`} data-testid="screen-composition-panel-source">
              <SourceAnchoringView
                client={client}
                documents={documents}
                activeSourceId={boundSource ?? sourceOverride}
                onSelectSource={setSourceOverride}
                onDocumentsMutated={onDocumentsMutated ?? (() => {})}
                onNavigateToDoc={onNavigateToDoc}
              />
            </section>
          );
        }
        return (
          <section key={`${panel.field}-${i}`} aria-label={`Panel ${panel.view}`} data-testid="screen-composition-panel-unsupported">
            <p>La vista «{panel.view}» de este panel no la monta surface.</p>
          </section>
        );
      })}
    </div>
  );
};
