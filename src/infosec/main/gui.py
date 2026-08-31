"""Точка входа приложения: ``infosec-hash`` или ``python -m infosec.main.gui``."""

import sys

from infosec.gui.app import run


def main() -> int:
    return run()


if __name__ == "__main__":
    sys.exit(main())
