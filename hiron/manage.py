#!/usr/bin/env python
"""Run the Django project from inside the legacy hiron folder."""
import os
import sys
from pathlib import Path


def main():
    current_dir = Path(__file__).resolve().parent
    project_root = current_dir.parent

    # Prefer the real project root so imports resolve like the root manage.py.
    current_dir_text = str(current_dir)
    sys.path = [path for path in sys.path if path != current_dir_text]
    sys.path.insert(0, str(project_root))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hiron.hiron.settings")

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Activate the virtual environment first, "
            "then install requirements if needed."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
