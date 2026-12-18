/**
 * El compositor: monta el componente que una composición de operaciones (un documento del
 * store, `operation-composition`) asigna a una operación de la taxonomía. Los componentes
 * salen de un catálogo por nombre; el compositor no conoce ninguno. Una operación sin
 * asignación, o asignada a un nombre que el catálogo no tiene, se dice en pantalla.
 */
import type { ComponentType } from "react";
import type { SldbClient } from "@sldb/surface-core/client";
import { bindingFor, type OperationBinding, type OperationComposition } from "@sldb/surface-core/operation-composition";

export interface OperationComponentProps {
  client: SldbClient;
  binding: OperationBinding;
  /** El argumento de la operación, tomado de `binding.binds_to` (p. ej. el documento seleccionado). */
  target: string | null;
}

export type ComponentCatalog = Record<string, ComponentType<OperationComponentProps>>;

export interface OperationCompositorProps {
  client: SldbClient;
  composition: OperationComposition;
  catalog: ComponentCatalog;
  operation: string;
  /** Lo que hay en pantalla, por nombre de ligadura (`selected_document` → su id). */
  bindings?: Record<string, string | null>;
}

export function OperationCompositor({ client, composition, catalog, operation, bindings = {} }: OperationCompositorProps) {
  const binding = bindingFor(composition, operation);
  if (!binding) return <p data-testid="compositor-missing">Ningún componente atiende la operación {operation}.</p>;
  const Component = catalog[binding.component];
  if (!Component) return <p data-testid="compositor-missing">La operación {operation} pide el componente {binding.component}, que esta superficie no tiene.</p>;
  const target = binding.binds_to ? (bindings[binding.binds_to] ?? null) : null;
  return (
    <div data-testid="compositor" data-operation={operation} data-component={binding.component}>
      <Component client={client} binding={binding} target={target} />
    </div>
  );
}
