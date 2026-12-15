# @sldb/surface-core

Contrato con SLDB, cliente HTTP (`createHttpClient`) y refs de ancla —incluidas
las de elementos de grafo (`doc#node/<id>`, `doc#edge/<id>`)— sin dependencia de
React ni de librerías de UI. Sirve igual a React 18 (`@sldb/surface`) que a
React 19.

La fuente vive en `surface/src/core` (capa L0 de `surface/contracts/layers.json`);
este paquete la construye a `dist/` ESM con tipos:

```sh
cd surface && npm run build:core   # o: npm run build --workspace=@sldb/surface-core
```

Uso: `import { createHttpClient, type EvaluatedView } from "@sldb/surface-core"`
o por subruta (`@sldb/surface-core/client`, `@sldb/surface-core/anchors`, …).

Nota: los imports internos de `core/` no llevan extensión, como en todo
surface; el paquete está pensado para consumirse a través de un bundler
(vite/rollup), igual que `@sldb/surface`.
