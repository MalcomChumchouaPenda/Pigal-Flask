from pathlib import Path


def check_config(required, config, exception_cls):
    missing = []
    for name in required:
        if name not in config:
            missing.append(f"'{name}' is missing in app.config")
    if len(missing) > 0:
        raise exception_cls("\n".join(missing))
