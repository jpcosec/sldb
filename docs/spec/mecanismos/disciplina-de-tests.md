# Disciplina de tests

Clase de página: mecanismo. Fecha: 2026-11-30. Aplica a `sldb` y a la frontera compartida con `kimun`.

## Principios

1. **Corpus sintético primero.** Ninguna prueba nueva puede leer ni mutar el `.sldb/` vivo del repositorio ni un proyecto consumidor real (`deskops`, `IR`, `graph_ui`). Toda prueba construye sus datos mínimos en `tmp_path` con `HOME` aislado, igual que `test/bases/sldb/cli/test_cli_full_use.py` y `test/project/fixtures/kernel_eval/corpus.py`.
2. **Trazabilidad al spec y a las operaciones.** Cada test declara en su docstring el invariante del spec (`PUE-*`, `HAL-*`, `GRA-*`, `ARB-*`, `CON-*`, `ANC-*`, `PRO-*`, `SOS-*`, `ACC-*`, `E2E-*`) o la operación canónica de `docs/architecture/command-taxonomy.md`. Se prueban propiedades de entrada/salida y preservación de estado, no snapshots frágiles.
3. **Brechas explícitas con `xfail(strict=True)`.** Una capacidad prometida que todavía no existe se registra como `@pytest.mark.xfail(strict=True, reason="...")` en `test/project/eval/test_kimun_core_eval.py`. Al ser estricto, cuando la implementación cierra la brecha el test falla por `XPASS` y obliga a promoverlo a prueba verde.
4. **Higiene de entornos opcionales.** Si una prueba requiere un binario o extra opcional (`pod-kimun-treesitter`, `[code]` de tree-sitter, adaptador semántico), declara `skipif` explícito con el artefacto faltante y nunca falla en silencio.

## Regla de entrada para cambios

- **Bug descubierto:** antes de corregir código, agregar un caso mínimo reproducible al corpus sintético (`test/project/fixtures/kernel_eval/`) o a `test/bases/sldb/cli/test_cli_full_use.py`.
- **Cierre de brecha entre `sldb` y `kimun`:** cada tarea de `kimun` que cubra una capacidad de `sldb` (modelos como clase + SHACL, hashes de contrato, lenguaje de predicados, cliente Python residente) debe promover su `xfail(strict=True)` correspondiente a test verde en `test/project/eval/test_kimun_core_eval.py`.
- **Cambio de comportamiento aprobado:** si una decisión del dueño retira o altera un contrato previo, el mismo cambio actualiza o retira el test citando la decisión (como `decisiones-pendientes.md` #13 en `kimun`).

## Escalera de validación

| Nivel | Cuándo corre | Comando en `sldb` | Comando en `kimun` |
|---|---|---|---|
| **Rápida (segundos)** | Antes de cada commit | `bash tools/check.sh --fast` | `bb lint` + tests del módulo tocado |
| **Evaluación de núcleo** | Al tocar kernel, modelos, o frontera `sldb`/`kimun` | `PYTHONPATH=src:. python3 -m pytest -v tests/eval/test_kimun_core_eval.py` | — |
| **Uso de CLI por operación** | Al tocar API o caras CLI/MCP | `PYTHONPATH=src python3 -m pytest -q tests/cli/test_cli_full_use.py` | — |
| **Cierre completo** | Antes de integrar/cerrar tarea | `bash tools/check.sh` + suites del área | `bb test`, `bb oracle`, `bin/kimun include check` |
