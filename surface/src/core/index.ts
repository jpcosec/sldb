/**
 * Entrada del paquete `@sldb/surface-core`: contrato, cliente HTTP y refs de
 * ancla, sin React. El resto de los módulos de `core/` se publica por subruta
 * (`@sldb/surface-core/<modulo>`); surface consume este paquete, no las rutas
 * relativas a `src/core`.
 */
export * from "./contract";
export { createHttpClient, SldbHttpError, SaveConflictError, type SldbClient } from "./client";
export { graphAnchorRef, parseGraphAnchorRef, type GraphAnchorRef, type GraphElementKind } from "./anchors";
export { saveMachine, type SaveContext, type SaveEvent } from "./save-machine";
export { editableSpans, fieldChange, type EditableSpan, type TextAnchor } from "./segment-edits";
export { bindingFor, parseOperationComposition, type OperationBinding, type OperationComposition } from "./operation-composition";
