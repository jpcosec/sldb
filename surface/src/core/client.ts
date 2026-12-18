/**
 * Cliente HTTP de `sldb serve`. Framework-agnóstico: solo usa `fetch`.
 * Toda escritura va por `/save` en modo batch con `expected` (control optimista).
 */
import type {
  CreateDocumentResult,
  FieldRankHit,
  DocumentSegments,
  Edge,
  ExtractionSegments,
  GraphDocument,
  LintReport,
  Payload,
  RankHit,
  RankParams,
  ChangeVerdict,
  ProposedChange,
  SaveChange,
  SaveResult,
  SchemaResponse,
  SimilarNode,
  StoresCheck,
  SimilarityResult,
  StoredDocument,
  ModelCatalogEntry,
  ModelDescription,
  ModelDraftOpResult,
  ModelValidationReport,
  ResolvedNotationView,
  EvaluatedView,
  AuthorityKind,
} from "./contract";

export class SldbHttpError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly body: unknown,
  ) {
    super(message);
    this.name = "SldbHttpError";
  }
}

/** El documento cambió en SLDB desde que se leyó: la escritura se rechazó sin tocar nada. */
export class SaveConflictError extends SldbHttpError {
  constructor(message: string, body: unknown) {
    super(message, 409, body);
    this.name = "SaveConflictError";
  }
}

export interface SldbClient {
  schema(): Promise<SchemaResponse>;
  documents(): Promise<GraphDocument[]>;
  /** `id`: el nombre del documento, o `Tipo/nombre` si el nombre se repite entre tipos (`core/doc-ref`). */
  document(id: string): Promise<StoredDocument>;
  segments(id: string): Promise<DocumentSegments>;
  extract(model: string, markdown: string): Promise<ExtractionSegments>;
  save(changes: SaveChange[]): Promise<SaveResult>;
  /** `POST /changes/propose`: planifica sin escribir y responde el veredicto común (con `plan`). */
  propose(changes: ProposedChange[]): Promise<ChangeVerdict>;
  /** `POST /changes/apply`: aplica el plan de `propose` (o su `batch`); `expectedStoreHash` es su `version`. */
  apply(plan: ProposedChange[] | string, expectedStoreHash?: string): Promise<ChangeVerdict>;
  /** `POST /changes/undo`: deshace los últimos `steps` lotes (o el `batch` indicado). */
  undo(opts?: { steps?: number; batch?: string }): Promise<ChangeVerdict>;
  /** Aristas del grafo; con `id` (`Model:name`) solo las que tocan ese documento. */
  getEdges(id?: string): Promise<Edge[]>;
  /** `GET /render?doc=`: markdown del documento tal como lo renderiza SLDB (con su frontmatter). */
  render(id: string): Promise<string>;
  /** Crea un documento nuevo (`POST /docs`). Errores 400/404/409/422 lanzan `SldbHttpError`. */
  createDocument(model: string, name: string, payload: Payload): Promise<CreateDocumentResult>;
  /** `GET /corpus/rank`. Devuelve un resultado de tres estados, nunca lanza por 409/404/red. */
  rank(params: RankParams & { fields?: false }): Promise<SimilarityResult<RankHit>>;
  rank(params: RankParams & { fields: true }): Promise<SimilarityResult<FieldRankHit>>;
  /** `GET /similar`: vecinos por grafo de un nodo (`Model:name`), con los mismos tres estados. */
  similar(id: string, opts?: { relations?: string[]; limit?: number; types?: string[] }): Promise<SimilarityResult<SimilarNode>>;
  /** `GET /stores`: ruta del store que sirve `sldb serve` (`store`). */
  storeInfo(): Promise<{ store: string; root?: string }>;
  /** `GET /stores/check`: integridad y divergencia modelo vs archivo en disco. */
  storesCheck(): Promise<StoresCheck>;
  /** Análisis que SLDB ya sirve; no se deriva nada de esto en el cliente. */
  lint(): Promise<LintReport>;
  isolated(): Promise<string[]>;
  cycles(limit?: number): Promise<string[][]>;
  /** SV02: Vista de notación resuelta (`GET /notations/view?spec=`). */
  notationView(spec: string): Promise<ResolvedNotationView>;
  /** Vista de proyección evaluada (`GET /views/projection/evaluate?view=`). */
  evaluateView(view: string): Promise<EvaluatedView>;
  /** SV04: Catálogo de modelos (`GET /models`). */
  modelsCatalog(): Promise<ModelCatalogEntry[]>;
  /** SV04: Descripción completa del contrato de un modelo (`GET /models/detail?model=`). */
  describeModel(model: string): Promise<ModelDescription>;
  /** SV04: Operaciones de edición draft, validación y promoción de modelos (`POST /models/*`). */
  addModelField(model: string, fieldName: string, fieldType: string, description: string, defaultValue?: unknown): Promise<ModelDraftOpResult>;
  removeModelField(model: string, fieldName: string): Promise<ModelDraftOpResult>;
  editModelMetadata(
    model: string,
    metadata: {
      authority?: AuthorityKind;
      containment?: Record<string, string[]>;
      references?: string[];
      compositions?: Record<string, unknown>;
      semantics?: Record<string, string[]>;
    },
  ): Promise<ModelDraftOpResult>;
  editModelTemplate(model: string, content: string): Promise<ModelDraftOpResult>;
  validateModelDraft(model: string): Promise<ModelValidationReport>;
  promoteModelDraft(model: string, backfill?: boolean): Promise<ModelValidationReport>;
}

type FetchLike = (input: string, init?: RequestInit) => Promise<Response>;

function errorMessage(body: unknown, status: number): string {
  if (body && typeof body === "object" && "error" in body && typeof body.error === "string") {
    return body.error;
  }
  return `SLDB respondió ${status}`;
}

function rankQuery(p: RankParams): string {
  const q = new URLSearchParams({ q: p.q });
  if (p.k !== undefined) q.set("k", String(p.k));
  if (p.threshold !== undefined) q.set("threshold", String(p.threshold));
  if (p.among?.length) q.set("among", p.among.join(","));
  if (p.fields) q.set("fields", "1");
  if (p.refresh) q.set("refresh", "1");
  return q.toString();
}

/** 200 → ok; 409 `not_indexed` → not_indexed; cualquier otra cosa (404, red, cuerpo raro) → unavailable. */
async function similarity<T>(fetchImpl: FetchLike, url: () => Promise<string>, pick: (body: unknown) => T[] | null): Promise<SimilarityResult<T>> {
  try {
    const response = await fetchImpl(await url());
    const body: unknown = await response.json().catch(() => null);
    if (response.status === 409 && (body as { kind?: string } | null)?.kind === "not_indexed") return { status: "not_indexed" };
    const hits = response.ok ? pick(body) : null;
    if (hits) return { status: "ok", hits };
    return { status: "unavailable", reason: errorMessage(body, response.status) };
  } catch (error) {
    return { status: "unavailable", reason: error instanceof Error ? error.message : "sin respuesta" };
  }
}

/** Lo que el cliente lee de `GET /api-doc` (W3C Hydra `ApiDocumentation`): sus links y la operación de cada uno. */
interface HydraLink {
  "hydra:title": string;
  "hydra:template"?: string;
  "hydra:supportedOperation": { "hydra:method": string }[];
}
interface HydraDoc {
  "hydra:supportedClass": { "hydra:supportedProperty": { "hydra:property": HydraLink }[] }[];
}

const API_DOC = "/api-doc";

export function createHttpClient(baseUrl: string, fetchImpl: FetchLike = (i, init) => fetch(i, init)): SldbClient {
  const root = baseUrl.replace(/\/$/, "");

  /** Se pide una sola vez; si falla se vuelve a intentar en el siguiente uso. */
  let documented: Promise<HydraLink[]> | undefined;
  const links = (): Promise<HydraLink[]> => {
    documented ??= fetchImpl(`${root}${API_DOC}`)
      .then(async (response) => {
        const body: unknown = await response.json().catch(() => null);
        if (!response.ok) throw new SldbHttpError(errorMessage(body, response.status), response.status, body);
        return (body as HydraDoc)["hydra:supportedClass"].flatMap((c) => c["hydra:supportedProperty"].map((p) => p["hydra:property"]));
      })
      .catch((error) => {
        documented = undefined;
        throw error;
      });
    return documented;
  };

  /** La URL de la operación `method name`: el link con ese `hydra:title` (o `hydra:template`) y ese método. */
  async function href(method: string, name: string): Promise<string> {
    const link = (await links()).find(
      (l) => (l["hydra:title"] === name || l["hydra:template"] === name) && l["hydra:supportedOperation"].some((o) => o["hydra:method"] === method),
    );
    if (!link) throw new Error(`sldb serve no documenta la operación ${method} ${name} en ${API_DOC}`);
    return `${root}${link["hydra:template"] ?? link["hydra:title"]}`;
  }

  async function request<T>(method: string, name: string, query = "", init?: RequestInit): Promise<T> {
    const response = await fetchImpl(`${await href(method, name)}${query}`, init);
    const body: unknown = await response.json().catch(() => null);
    if (response.status === 409) throw new SaveConflictError(errorMessage(body, 409), body);
    if (!response.ok) throw new SldbHttpError(errorMessage(body, response.status), response.status, body);
    return body as T;
  }

  const get = <T>(name: string, query = "") => request<T>("GET", name, query);
  const post = <T>(name: string, body: unknown) =>
    request<T>("POST", name, "", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

  /** Un rechazo/conflicto de `/changes/*` también es un veredicto: se devuelve, no se lanza. */
  const verdict = async (call: Promise<ChangeVerdict>): Promise<ChangeVerdict> => {
    try {
      return await call;
    } catch (error) {
      const body = error instanceof SldbHttpError ? error.body : null;
      if (body && typeof body === "object" && "status" in body) return body as ChangeVerdict;
      throw error;
    }
  };

  return {
    schema: () => get<SchemaResponse>("/schema"),
    documents: async () => (await get<{ documents: GraphDocument[] }>("/graph")).documents,
    document: (id) => get<StoredDocument>("/document", `?id=${encodeURIComponent(id)}`),
    segments: (id) => get<DocumentSegments>("/document/segments", `?id=${encodeURIComponent(id)}`),
    extract: (model, markdown) => post<ExtractionSegments>("/extract/segments", { model, markdown }),
    save: (changes) => post<SaveResult>("/save", { changes }),
    propose: (changes) => verdict(post<ChangeVerdict>("/changes/propose", { changes })),
    apply: (plan, expectedStoreHash) =>
      verdict(
        post<ChangeVerdict>("/changes/apply", {
          ...(typeof plan === "string" ? { batch: plan } : { plan }),
          ...(expectedStoreHash ? { expected_store_hash: expectedStoreHash } : {}),
        }),
      ),
    undo: (opts = {}) => verdict(post<ChangeVerdict>("/changes/undo", opts)),
    getEdges: async (id) => (await get<{ edges: Edge[] }>("/edges", id ? `?id=${encodeURIComponent(id)}` : "")).edges,
    render: async (id) => (await get<{ markdown: string }>("/render", `?doc=${encodeURIComponent(id)}`)).markdown,
    createDocument: (model, name, payload) => post<CreateDocumentResult>("/docs", { model, name, payload }),
    rank: ((p: RankParams) =>
      similarity(fetchImpl, async () => `${await href("GET", "/corpus/rank")}?${rankQuery(p)}`, (b) => ((b as { hits?: unknown[] })?.hits ?? null) as never)) as SldbClient["rank"],
    similar: (id, opts = {}) => {
      const q = new URLSearchParams({ id });
      if (opts.relations?.length) q.set("relations", opts.relations.join(","));
      if (opts.limit !== undefined) q.set("limit", String(opts.limit));
      if (opts.types?.length) q.set("types", opts.types.join(","));
      return similarity<SimilarNode>(fetchImpl, async () => `${await href("GET", "/similar")}?${q}`, (b) => ((b as { similar?: SimilarNode[] })?.similar ?? null));
    },
    storeInfo: () => get<{ store: string; root?: string }>("/stores"),
    storesCheck: () => get<StoresCheck>("/stores/check"),
    lint: () => get<LintReport>("/lint"),
    isolated: async () => (await get<{ isolated: string[] }>("/graph/isolated")).isolated,
    cycles: async (limit = 20) => (await get<{ cycles: string[][] }>("/graph/cycles", `?limit=${limit}`)).cycles,
    notationView: (spec) => get<ResolvedNotationView>("/notations/view", `?spec=${encodeURIComponent(spec.replace(/^SpecDoc:/, ""))}`),
    evaluateView: (view) => get<EvaluatedView>("/views/projection/evaluate", `?view=${encodeURIComponent(view)}`),
    modelsCatalog: async () => (await get<{ models: ModelCatalogEntry[] }>("/models")).models,
    describeModel: async (model) => {
      const res = await get<{ ok: boolean; model?: ModelDescription; error?: string }>("/models/detail", `?model=${encodeURIComponent(model)}`);
      if (!res.ok || !res.model) throw new SldbHttpError(res.error ?? `No se pudo describir ${model}`, 400, res);
      return res.model;
    },
    addModelField: (model, field_name, field_type, description, defaultVal) =>
      post<ModelDraftOpResult>("/models/fields-add", { model, field_name, field_type, description, default: defaultVal }),
    removeModelField: (model, field_name) =>
      post<ModelDraftOpResult>("/models/fields-remove", { model, field_name }),
    editModelMetadata: (model, metadata) =>
      post<ModelDraftOpResult>("/models/metadata-edit", { model, ...metadata }),
    editModelTemplate: (model, content) =>
      post<ModelDraftOpResult>("/models/template-edit", { model, content }),
    validateModelDraft: (model) =>
      post<ModelValidationReport>("/models/validate", { model }),
    promoteModelDraft: (model, backfill = false) =>
      post<ModelValidationReport>("/models/promote", { model, backfill }),
  };
}
