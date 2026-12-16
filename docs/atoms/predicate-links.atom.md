# Predicate Links

Links con semántica relacional explícita usando `[predicate:: [[target]]]`.

## Sintaxis

```markdown
[implements:: [[spec-001]]]
[grounded_by:: [[research-paper]]]
[depends_on:: [[service-api]]]
```

- `predicate` identifica la relación.
- `target` identifica el documento relacionado.
- Cada store mantiene su propio vocabulario de predicates.

## Registro del store

Las definiciones viven en `.sldb/core/store_index.yaml`:

```yaml
predicates:
  - name: implements
    axis: HOW
    description: Identifies what the source implements.
```

Los predicates iniciales son editables y removibles. Los predicates no registrados se recuperan con eje `CUSTOM`.

## CLI

No hay un grupo de comandos de predicados (el grupo `predicates` se retiró el 2026-12-14): las definiciones se declaran en la sección `predicates:` de `.sldb/store.yaml` y se aplican al índice reconstruyendo el store:

```bash
sldb stores build --store .sldb
sldb stores check --store .sldb
```

`docs recover` consulta el registro del store:

```bash
sldb docs recover doc.md --store .sldb --format json
```

Salida relevante:

```json
{
  "target": "service-api",
  "kind": "predicate_link",
  "predicate": "depends_on",
  "w5h1_type": "DEPENDENCY"
}
```

## Predicates iniciales

| Predicate | Eje |
|---|---|
| `is_solved_by` | `HOW` |
| `implements` | `HOW` |
| `mathematically_proves` | `WHY` |
| `explains_failure_of` | `WHY` |
| `grounded_by` | `PROVENANCE` |
| `restricts` | `WHEN_WHERE` |
| `defines` | `WHAT` |
