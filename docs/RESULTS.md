# Resultados

Cada dato se marca como **medido** (registrado por una herramienta), **estimado** o
**no disponible**.

## Experimento A

Issue #1 *Fix incorrect available-stock calculation*, nivel 1 (encargo manual, fusión aprobada por
el operador). 2026-12-28. Archon v0.21.0, pack `f71bde0`, modelos ajustados a Pro,
`concurrency.runs: 1`.

### Ciclo completo

| Etapa | Resultado | Duración | Coste equiv. API | Tokens entrada / salida |
|---|---|---|---|---|
| order | ready | 1 min | — | — |
| triage | build | 1 min | $0.13 | 95k / 3.6k |
| complexity | recorded | <1 min | $0.04 | 38k / 0.6k |
| link | place (sin dependencias) | 1 min | $0.14 | 100k / 2.4k |
| plan (Opus) | planned | 2 min | $0.37 | 135k / 6.9k |
| build 1 | built (+123/−4) | 1 min | $0.25 | 186k / 6.7k |
| check 1 (review, tests, product, verdict, report) | **return**: 2 correcciones obligatorias | 6 min | $0.90 | 854k / 43.6k |
| build 2 | built (+116/−4) | 2 min | $0.15 | 282k / 5.3k |
| check 2 | approve | 11 min | $0.72 | 1,032k / 29.4k |
| host | ready (CI verde) | 3 min | $0.21 | 312k / 10.9k |
| landgate | ask (en sombra: *la política lo habría fusionado*) | 2 min | $0.28 | 238k / 3.5k |
| espera al operador | `land` | 3 min | — | — |
| land | landed (PR #10, squash) | 1 min | $0.23 | 173k / 2.1k |
| landed | clear | <1 min | $0.08 | 88k / 1.1k |
| discoveries | creó la issue #11 | 3 min | $0.33 | 370k / 7.1k |
| remaining | closed | <1 min | — | — |

### Métricas

| Métrica | Valor | Tipo |
|---|---|---|
| Tiempo encargo → fusión | 34 min (3 de espera humana) | medido |
| Tiempo encargo → fin del item | 38 min | medido |
| Coste total equivalente con API key | $3.83 (23/23 nodos de IA registrados) | medido por Archon; con suscripción Pro no se cobra |
| Tokens | 3,903,309 entrada / 123,194 salida | medido |
| Rondas de corrección | 1 | medido |
| Intervenciones humanas | 2 (encargo y `land`) | medido |
| CI | verde en el PR y en `main` tras la fusión | medido |
| Cierre de la issue | automático por `Closes #1`, 2 s después de la fusión | medido |
| Aceptación independiente #1 | 4/4 | medido |
| Regresiones (aceptación y tests del repo) | 0; tests del repo 28 → 37, cobertura 94 % | medido |
| Trabajo descubierto | issue #11 (atomicidad ante concurrencia) | medido |
| Consumo de la cuota Pro | — | no disponible (solo en claude.ai) |

### Observaciones

- La revisión encontró un caso límite real (reponer stock en filas con `available` negativo
  heredado del bug) y dos tests redundantes, comprobados con mutaciones.
- Al proteger los ajustes de stock, el cambio resuelve también la issue #2. El factory lo dijo en el
  PR y dejó la #2 abierta porque sus criterios no eran el objetivo de la #1.
- El 42 % del coste está en las dos rondas de revisión.
- Archon 0.21 exige `archon project add` antes del primer encargo, y la consola web solo responde a
  navegadores (cabecera `Accept: text/html`).
