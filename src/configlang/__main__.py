"""Точка входа при запуске пакета через python -m configlang."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
