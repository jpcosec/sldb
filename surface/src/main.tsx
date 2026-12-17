import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { createHttpClient } from "@sldb/surface-core/client";
import { crearSubidaDeImagenes } from "@sldb/surface-core/imagenes";
import { SldbProvider } from "./react/context";
import { WorkbenchShell } from "./app/WorkbenchShell";
import { Theme } from "@astryxdesign/core/theme";
import { stoneTheme } from "@astryxdesign/theme-stone/built";
import "@astryxdesign/theme-stone/fonts.css";
import "@astryxdesign/core/reset.css";
import "@astryxdesign/core/astryx.css";
import "@astryxdesign/theme-stone/theme.css";
import "./styles/paper-tokens.css";
import "./styles/reactflow-astryx.css";

// La superficie legacy (y su app.css) se carga como chunk aparte, solo en `#/legacy`:
// así Vite no inyecta app.css en el bundle principal del Workbench.
const LegacyApp = lazy(() => import("./views/App").then((m) => ({ default: m.App })));

const baseUrl = import.meta.env.VITE_SLDB_URL ?? "/sldb";
const client = createHttpClient(baseUrl);
// Solo si quien sirve la superficie guarda imágenes (URL de subida en VITE_IMAGENES_URL).
const subirImagen = import.meta.env.VITE_IMAGENES_URL ? crearSubidaDeImagenes(import.meta.env.VITE_IMAGENES_URL) : undefined;
const useLegacySurface =
  typeof window !== "undefined" && window.location.hash.startsWith("#/legacy");

createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    {/* El papel solo existe en claro; con "system" un equipo en oscuro pinta el texto blanco sobre papel. */}
    <Theme theme={stoneTheme} mode={useLegacySurface ? "system" : "light"}>
    <SldbProvider client={client} subirImagen={subirImagen}>
      {useLegacySurface ? (
        <Suspense fallback={null}>
          <LegacyApp />
        </Suspense>
      ) : (
        <WorkbenchShell baseUrl={baseUrl} client={client} subirImagen={subirImagen} />
      )}
    </SldbProvider>
    </Theme>
  </StrictMode>,
);
