# Instalación

## Entorno del laboratorio (verificado el 2026-12-24)

Host: Windows 11 con WSL2 (2.7.14, kernel 6.18.33) y Ubuntu 24.04.5 LTS, con systemd activo.

| Componente | Versión | Ubicación (Ubuntu) | Método |
|------------|---------|--------------------|--------|
| git | 2.43.0 | `/usr/bin` | apt |
| GitHub CLI | 2.108.0 | `/usr/bin` | repositorio apt oficial de GitHub |
| jq / unzip / build-essential | 1.7 / 6.00 / gcc 13.3 | `/usr/bin` | apt |
| Python | 3.12.3 | `/usr/bin` | sistema |
| uv | 0.14.0 | `~/.local/bin` | instalador oficial de Astral |
| Bun | 1.5.0 | `~/.bun/bin` (enlace en `~/.local/bin`) | instalador oficial de bun.sh |
| Claude Code | 2.1.358 | `~/.local/bin` | instalador oficial de Anthropic |
| Archon CLI | v0.20.2 (binario) | `~/.local/bin` | `archon.diy/install` + `--providers claude` |

`archon doctor` → "All checks passed".

## Pasos

1. Instalar Ubuntu en WSL2: `wsl --install -d Ubuntu-24.04` (pide crear usuario).
2. Paquetes del sistema (con sudo): `unzip jq wget build-essential` y `gh` desde
   `https://cli.github.com/packages`.
3. Instaladores de usuario (sin sudo), revisados antes de ejecutarlos:
   - `curl -fsSL https://astral.sh/uv/install.sh | sh`
   - `curl -fsSL https://claude.ai/install.sh | bash`
   - `curl -fsSL https://archon.diy/install | INSTALL_DIR="$HOME/.local/bin" bash -s -- --providers claude`
   - `curl -fsSL https://bun.sh/install | bash` (lo necesitan 18 workflows con nodos de script)
4. Iniciar sesión en Claude Code dentro de Ubuntu: `claude`, luego elegir el método.
   Verificar con `claude auth status`.
5. `archon doctor`.

## Autenticación (sin secretos)

- **Claude**: suscripción Pro de claude.ai vía `claude` / `/login`. No se usa API key.
- **GitHub (administración)**: `gh` en Windows con la cuenta del propietario. Solo para
  tareas humanas (crear el repo, ajustes, push inicial).
- **GitHub (factory)**: token fine-grained limitado a este repositorio, sin permiso
  "Workflows" ni "Administration". Pendiente de crear (fase 5).

## Aplicación

```bash
uv sync
uv run pytest
```

Dependencias resueltas en `uv.lock`; versiones principales en la primera instalación:
FastAPI 0.168.4, Starlette 1.11.2, SQLAlchemy 2.1.10, Pydantic 2.14.4, Uvicorn 0.58.0,
pytest 9.2.0, ruff 0.17.8, httpx2 2.18.2.
