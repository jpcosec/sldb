/**
 * Pantalla compuesta desde un documento del store: lee la composición sembrada por un paquete
 * (`core/screen-composition`) y monta, sin código por paquete, los editores que nombra.
 * Las categorías son el índice (cada ítem selecciona su diagrama) y cada panel monta la vista
 * de surface que declara: `diagram` (editor de grafo) o `source` (editor de texto), este
 * último ligado al nodo seleccionado en el grafo cuando su `binds_to` es `selected_node`.
 */
import React, { useState } from "react";
import type { SldbClient } from "../core/client";
import type { GraphDocument } from "../core/contract";
import type { ScreenComposition } from "../core/screen-composition";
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

  return (
    <div data-testid="screen-composition-view">
      <header style={{ padding: "12px 16px 0" }}>
        <h1 style={{ margin: 0 }}>{composition.title || "Composición de pantalla"}</h1>
        {composition.description && <p style={{ margin: "4px 0 0" }}>{composition.description}</p>}
      </header>

      <nav aria-label="Categorías de la composición" style={{ padding: "12px 16px", display: "flex", gap: 16, flexWrap: "wrap" }}>
        {composition.categories.map((category) => (
          <section key={category.name} aria-label={category.name}>
            <h2 style={{ margin: "0 0 6px", fontSize: 13 }}>{category.name}</h2>
            <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
              {category.items.map((item) => (
                <li key={item.id}>
                  <button
                    type="button"
                    data-testid="screen-composition-item"
                    data-item-id={item.id}
                    aria-pressed={selectedItemId === item.id}
                    onClick={() => {
                      setSelectedItemId(item.id);
                      setSelectedNodeDoc(null);
                      setSourceOverride(null);
                    }}
                  >
                    {item.title}
                  </button>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </nav>

      {composition.panels.map((panel, i) => {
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
