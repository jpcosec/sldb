import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import { astryxStylex } from "@astryxdesign/build/vite";
import { assistantPlugin } from "./assistant/vite-plugin";

// El workspace @sldb/surface-core se consume desde su fuente en desarrollo/test
// (sin esperar a `dist/`); fuera del workspace manda el `dist/` publicado.
const coreDir = fileURLToPath(new URL("./src/core", import.meta.url));

// En desarrollo, /sldb se redirige al `sldb serve` y /desk a la vista HTTP de deskops.
const sldbTarget = process.env.SLDB_TARGET ?? "http://127.0.0.1:8085";
const deskTarget = process.env.DESK_TARGET ?? "http://127.0.0.1:8091";

export default defineConfig({
  // El asistente (solo en `vite dev`) edita el mismo store que sirve `sldb serve`.
  plugins: [react(), astryxStylex(), assistantPlugin({ sldbTarget })],
  resolve: {
    alias: [
      { find: /^@sldb\/surface-core$/, replacement: `${coreDir}/index.ts` },
      { find: /^@sldb\/surface-core\/(.+)$/, replacement: `${coreDir}/$1` },
    ],
  },
  build: { rollupOptions: { input: { main: "index.html" } } },
  server: {
    proxy: {
      "/sldb": { target: sldbTarget, changeOrigin: true, rewrite: (path) => path.replace(/^\/sldb/, "") },
      "/desk": { target: deskTarget, changeOrigin: true, rewrite: (path) => path.replace(/^\/desk/, "") },
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test-setup.ts"],
    // dev/astryx-probe es un paquete aparte, con sus propias dependencias y pruebas.
    exclude: ["**/node_modules/**", "dev/**"],
  },
});
