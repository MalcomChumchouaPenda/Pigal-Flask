from pathlib import Path


def to_import_path(path, root):
    path = Path(path)
    root = Path(root)
    relative = path.relative_to(root)
    if relative.name == "__init__.py":
        relative = relative.parent
    else:
        relative = relative.with_suffix("")
    return ".".join(relative.parts)


def check_config(required, config, exception_cls):
    missing = []
    for name in required:
        if name not in config:
            missing.append(f"'{name}' is missing in app.config")
    if len(missing) > 0:
        raise exception_cls("\n".join(missing))
