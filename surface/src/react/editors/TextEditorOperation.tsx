/** `text_editor` en el catálogo del compositor: carga los segmentos del documento ligado y monta el editor de texto. */
import { useEffect, useState } from "react";
import type { DocumentSegments } from "@sldb/surface-core/contract";
import type { OperationComponentProps } from "../OperationCompositor";
import { TextDocumentEditor } from "./TextDocumentEditor";

export function TextEditorOperation({ client, target }: OperationComponentProps) {
  const [data, setData] = useState<DocumentSegments | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    setData(null);
    setError(null);
    if (target) client.segments(target).then((d) => alive && setData(d), (e: Error) => alive && setError(e.message));
    return () => {
      alive = false;
    };
  }, [client, target]);
  if (!target) return <p>Elige un documento.</p>;
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p>Cargando {target}…</p>;
  return <TextDocumentEditor client={client} data={data} />;
}

export const defaultCatalog = { text_editor: TextEditorOperation };
