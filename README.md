# AI Software Factory Lab

Laboratorio aislado para evaluar un **AI Software Factory** basado en
[Archon](https://archon.diy) y el pack
[archon-software-factory](https://github.com/dynamous-community/archon-software-factory),
con Claude Code como proveedor de IA.

La aplicación de este repositorio (una API REST de inventario) es solo el
**código de prueba** sobre el que trabaja el factory. Contiene defectos y
funcionalidades pendientes intencionados, registrados como issues de GitHub,
que el factory debe resolver por sí mismo.

## Aplicación

- Python 3.12 · FastAPI · SQLAlchemy 2 · SQLite · Pytest · Ruff · uv

```bash
uv sync
uv run uvicorn app.main:app --reload   # docs en http://127.0.0.1:8000/docs
uv run pytest --cov=app
uv run ruff check . && uv run ruff format --check .
```

La base de datos se configura con `INVENTORY_DATABASE_URL`
(por defecto `sqlite:///./inventory.db`).

## Documentación

- [Arquitectura](docs/ARCHITECTURE.md)
- [Instalación](docs/INSTALLATION.md)
- [Configuración del factory](docs/FACTORY_SETUP.md)
- [Operación](docs/OPERATIONS.md)
- [Experimentos](docs/EXPERIMENTS.md) · [Resultados](docs/RESULTS.md)
