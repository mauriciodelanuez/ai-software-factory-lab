# Arquitectura

## Visión general

```
GitHub (issues, PRs, Actions)
        ▲   │  forge-github plugin (gh, token fine-grained limitado a este repo)
        │   ▼
Archon Core (WSL2 Ubuntu 24.04)  ── SQLite ~/.archon/archon.db, consola `archon serve`
  └─ pack dynamous-community/archon-software-factory
       triage → plan → split → build → check → land gate → land → backlog drain
  └─ proveedor claude → Claude Code CLI (suscripción)
  └─ worktrees git aislados por ejecución
        │
        ▼
Este repositorio (código de prueba: API de inventario)
```

Fuera del repositorio y fuera de los worktrees de los agentes:

- Credenciales (tokens de GitHub, sesión de Claude).
- Configuración privilegiada de Archon (`~/.archon/`, bindings, triggers, scheduler).
- Tests de aceptación independientes usados para validar las soluciones.

## Aplicación de prueba

| Capa | Ruta | Responsabilidad |
|------|------|-----------------|
| API | `app/api/` | Rutas HTTP, códigos de estado, validación de entrada |
| Servicios | `app/services/` | Reglas de negocio de inventario |
| Modelos | `app/models/` | Modelo ORM `Product` y esquemas Pydantic |
| Base de datos | `app/database/` | Engine SQLAlchemy, sesión por petición |

Conceptos de stock:

- `quantity`: unidades físicas en almacén.
- `reserved`: unidades reservadas para pedidos pendientes.
- `available`: unidades que aún se pueden vender o reservar.

## Controles de seguridad

| Control | Dónde | Qué impide | Verificado |
|---------|-------|------------|------------|
| Token fine-grained sin "Workflows" | GitHub | Que el factory modifique `.github/workflows/` | Push rechazado: *refusing to allow a Personal Access Token to create or update workflow* |
| Token sin "Administration" | GitHub | Cambiar ajustes, webhooks o secretos del repo | `hooks` y `actions/secrets` → 403 |
| Protección de `main` (check `lint-and-test` obligatorio, rama al día, también para admins, sin force-push ni borrado) | GitHub | Fusionar con el CI en rojo o escribir directamente en `main` | Push directo rechazado: *GH006 Protected branch update failed* |
| Límites de interacción `collaborators_only` (hasta 2027-06-28) | GitHub | Que terceros abran issues, comenten o abran PRs en el repo público | Configurado vía API |
| `--labellers mauriciodelanuez` y entrada por etiqueta desactivada (nivel 1) | Archon | Que otros encarguen trabajo con etiquetas | `archon event list` |
| `land_gate` en `shadow` | Archon | Fusiones sin aprobación humana | Ajuste por defecto |
| `concurrency.runs: 1` | Archon (`~/.archon/config.yaml`) | Varias ejecuciones simultáneas consumiendo cuota | `archon doctor` |
| Tests de aceptación fuera del repo | Windows (`lab-ops/`) | Que los agentes adapten la validación a su solución | Pendiente: WSL aún puede leer `/mnt/c` |

**Por qué el repositorio es público.** Con una cuenta gratuita, un repo privado no admite protección
de ramas y un token fine-grained no puede leer el resultado del CI. Como repo público ambas cosas
funcionan; el riesgo de contenido malicioso de terceros (prompt injection) se acota con los límites
de interacción. El código es de prueba y no contiene nada de Tecbrain. Una instalación real usaría un
repo privado con plan de pago y una GitHub App.

**Limitación conocida.** El token actúa como la cuenta del propietario: en GitHub las acciones del
factory y las humanas aparecen con el mismo usuario. La atribución se obtiene de los registros de
Archon.

## Controles de calidad

- CI de GitHub Actions (`.github/workflows/ci.yml`): ruff check, ruff format,
  tests unitarios, tests de integración y cobertura.
- Reglas para agentes en `AGENTS.md` (referenciado desde `CLAUDE.md`).
