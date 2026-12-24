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

## Controles de calidad

- CI de GitHub Actions (`.github/workflows/ci.yml`): ruff check, ruff format,
  tests unitarios, tests de integración y cobertura.
- Reglas para agentes en `AGENTS.md` (referenciado desde `CLAUDE.md`).
