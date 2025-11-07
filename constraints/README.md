# Constraints y Lock de Dependencias

Para evitar drift entre entornos, usa `make lock` tras instalar las dependencias en el entorno CI/local.

- `make lock` genera `constraints/requirements.lock.txt` con `pip freeze`.
- En CI, instala con: `pip install -r constraints/requirements.lock.txt`.
- Para actualizar, re-instala deps (por ejemplo `pip install -e .[dev] --upgrade`) y vuelve a ejecutar `make lock`.

Alternativas recomendadas:
- `pip-tools` (`pip-compile`) para lock reproducible desde `pyproject.toml`.
- `uv pip compile` para producir locks ultrarrápidos.