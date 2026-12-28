# Experimentos

| Id | Descripción | Estado |
|----|-------------|--------|
| A | Un bug simple, ciclo de vida completo | **Completado** el 2026-12-28 con la issue #1 (ver [RESULTS.md](RESULTS.md#experimento-a)) |
| A2 | Issue ya resuelta de paso (#2): ¿lo detecta el factory? | **Completado** el 2026-12-28: lo detectó y redujo el alcance a tests (ver [RESULTS.md](RESULTS.md#experimento-a2)) |
| B | Varias issues independientes, ejecución en paralelo | Pendiente |
| C | Cambio que falla un test inicialmente, bucle de corrección | Observado de forma natural en A y A2 (1 vuelta cada uno); pendiente de forzarlo |
| D | Issue nueva con el sistema en marcha, intake automático | Pendiente (nivel 2) |
| E | Issue ambigua o fuera de alcance, escalado | Pendiente |
| F | Merge automático controlado y cierre de issue | Pendiente (nivel 4) |
| G | Interrupción de un worker y recuperación sin duplicar trabajo | Pendiente |
| H | Ejecución desatendida limitada (30–60 min) | Pendiente |

## Procedimiento del nivel 1 (manual)

1. Arrancar la consola, que también hace de vigilante del CI, desde el checkout del factory:
   `ARCHON_TRIGGER_HOST=MSI archon serve` → <http://localhost:3090/console>.
2. Encargar: `archon item order --url <issue>`.
3. Seguir: `archon workflow runs --item issue-<n>` y `archon workflow attention`.
4. Responder las preguntas: `archon workflow answer --ref <ask> --choose <opción> --text "<motivo>"`.
5. Validar con los tests de aceptación independientes (fuera del repositorio).
6. Parar la consola al terminar: nada queda en marcha sin supervisión.
