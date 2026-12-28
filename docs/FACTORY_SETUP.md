# Configuración del factory

Seguida según el Guided Setup oficial de
[`dynamous-community/archon-software-factory`](https://github.com/dynamous-community/archon-software-factory)
(commit `f71bde0`), sobre Archon v0.21.0 en Ubuntu 24.04 (WSL2). Fecha: 2026-12-28.

## Pasos y decisiones

| Paso | Qué se hizo | Decisión y motivo |
|------|-------------|-------------------|
| 0 | `gh` en Ubuntu con token fine-grained; remoto en `github.com`; CI en `.github/workflows/ci.yml` | Credencial propia del factory, separada de la de administración |
| 1 | Archon instalado con el instalador oficial y actualizado a v0.21.0 | El pack exige ≥ 0.21.0 y los plugins deben ir a la misma versión |
| 2 | Proveedor `claude`, sesión de Claude Code (suscripción Pro) | Sin API key: coste fijo; el límite real es la cuota de uso |
| 3 | Modelos en `~/.archon/bindings/ai-software-factory-lab/models.yaml` | Ajuste a Pro: Opus solo para `@planner`; Sonnet para construir, revisar y juzgar; Haiku para `@reporter`. `@land-gate` pasará a Opus antes del nivel 4 |
| 4 | `concurrency.runs: 1` en `~/.archon/config.yaml` | Una ejecución a la vez: consumo secuencial y trazas fáciles de seguir |
| 5 | Plugin `forge-github` y `archon forge check` con las 22 operaciones del pack | Todas soportadas; la lectura del CI (`checks.commit`) exige repo público con este token |
| 6 | Pack instalado (55 workflows válidos) | — |
| 7 | `archon pack bindings ... --config <models.yaml> --labellers mauriciodelanuez --apply` | 118 reglas registradas; `archon trigger check` sin problemas. Host de ejecución: `MSI` |
| 7b | `archon event remove` de `order-on-label` e `inspect-on-label` | La entrada por etiqueta se activa en el nivel 2; en el nivel 1 los encargos son manuales |
| 8 | Skills `archon-cli` y `archon-software-factory` para el usuario | Claude Code sabe operar Archon y el factory |
| 9 | Ajustes y políticas del proyecto (este repo, `.archon/`) | Ver abajo |

Ficheros generados fuera del repositorio (nombran rutas de la máquina y no se versionan):
`~/.archon/bindings/mauriciodelanuez/ai-software-factory-lab/`, `~/.archon/triggers/`,
`~/.archon/events/`.

## Ajustes del proyecto

[`.archon/packs/dynamous-community.archon-software-factory.yaml`](../.archon/packs/dynamous-community.archon-software-factory.yaml):

- `test_policy` → [`.archon/factory/policy/tests.md`](../.archon/factory/policy/tests.md)
- `land_policy` → [`.archon/factory/policy/land.md`](../.archon/factory/policy/land.md)
- `in_work_label: status:in-progress`
- `land_gate` sin definir (= `shadow`): toda fusión la decide una persona; la puerta solo informa de
  lo que habría hecho la política.
- `shadows`, `drain` y `member_issues` con sus valores por defecto (`off`, `off`, activado).

Las respuestas ya dadas se registran en [`.archon/factory/policy/rulings.md`](../.archon/factory/policy/rulings.md).

## Cómo encargar una issue (nivel 1)

Una sola vez por instalación (Archon 0.21 lo exige antes del primer encargo; la guía del pack, escrita
para 0.20, dice que no hace falta):

```bash
archon project add --path ~/dev/ai-software-factory-lab
```

La consola (`ARCHON_TRIGGER_HOST=MSI archon serve`, <http://localhost:3090/console>) también hace
de vigilante del CI. Solo responde a navegadores: una petición sin `Accept: text/html` recibe 404.

```bash
cd ~/dev/ai-software-factory-lab
archon item order --url https://github.com/mauriciodelanuez/ai-software-factory-lab/issues/<n>
archon workflow runs --item issue-<n>     # dónde está
archon workflow attention                 # qué espera una respuesta
```
