/** `/api-doc` de un servidor falso: lo que `sldb serve` documenta, para las pruebas del cliente. */
export type DocumentedRoute = readonly [method: string, path: string];

export const DOCUMENTED_ROUTES: DocumentedRoute[] = [
  ["GET", "/schema"], ["GET", "/graph"], ["GET", "/document"], ["GET", "/document/segments"], ["POST", "/extract/segments"],
  ["POST", "/save"], ["POST", "/changes/propose"], ["POST", "/changes/apply"], ["POST", "/changes/undo"],
  ["GET", "/edges"], ["GET", "/render"], ["POST", "/docs"], ["GET", "/corpus/rank"], ["GET", "/similar"],
  ["GET", "/stores"], ["GET", "/stores/check"], ["GET", "/lint"], ["GET", "/graph/isolated"], ["GET", "/graph/cycles"],
  ["GET", "/notations/view"], ["GET", "/views/projection/evaluate"], ["GET", "/models"], ["GET", "/models/detail"],
  ["POST", "/models/fields-add"], ["POST", "/models/fields-remove"], ["POST", "/models/metadata-edit"],
  ["POST", "/models/template-edit"], ["POST", "/models/validate"], ["POST", "/models/promote"],
];

/** Un `hydra:ApiDocumentation` con un `hydra:Link` por ruta (`{x}` en la ruta lo vuelve `hydra:TemplatedLink`). */
export function apiDoc(routes: DocumentedRoute[] = DOCUMENTED_ROUTES): unknown {
  const property = routes.map(([method, path]) => ({
    "hydra:property": {
      "@type": path.includes("{") ? "hydra:TemplatedLink" : "hydra:Link",
      "hydra:title": path,
      ...(path.includes("{") ? { "hydra:template": path } : {}),
      "hydra:supportedOperation": [{ "@type": "hydra:Operation", "hydra:method": method }],
    },
  }));
  return { "@type": "hydra:ApiDocumentation", "hydra:supportedClass": [{ "hydra:supportedProperty": property }] };
}

type FetchLike = (input: string, init?: RequestInit) => Promise<Response>;

/** Responde `/api-doc` y deja pasar lo demás al `fetch` falso, que así no ve esa llamada. */
export function withApiDoc(fetchImpl: FetchLike, routes?: DocumentedRoute[]): FetchLike {
  return (input, init) =>
    input.endsWith("/api-doc") ? Promise.resolve(new Response(JSON.stringify(apiDoc(routes)), { status: 200 })) : fetchImpl(input, init);
}
