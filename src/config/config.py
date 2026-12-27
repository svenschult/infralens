import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.json"


class ConfigError(ValueError):
    """Startfehler ohne lokale Pfade oder Konfigurationsinhalte."""


def _reject_constant(value):
    # Der Standarddecoder akzeptiert sonst auch NaN und Infinity.
    raise ValueError


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def load_config():
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"),
                            object_pairs_hook=_unique_fields, parse_constant=_reject_constant)
    except OSError:
        raise ConfigError("Projektkonfiguration fehlt oder ist nicht lesbar. "
                          "Bitte config/settings.json und Leserechte prüfen.") from None
    except (ValueError, RecursionError):
        raise ConfigError("Bitte config/settings.json auf UTF-8, gültiges JSON "
                          "und doppelte Einträge prüfen.") from None

    if not isinstance(config, dict):
        raise ConfigError("Die Projektkonfiguration muss ein JSON-Objekt sein.")
    for key in ("scan_directory", "scan_file", "report_directory", "history_directory"):
        value = config.get(key)
        if (not isinstance(value, str) or not value.strip() or not value.isprintable()
                or (Path(value).anchor and not Path(value).is_absolute())):
            raise ConfigError(f"Bitte den Pfad für {key} in config/settings.json prüfen.")
    for key in ("enable_ai", "enable_nis2"):
        if key in config and not isinstance(config[key], bool):
            raise ConfigError(f"Für {key} in config/settings.json bitte true oder false angeben.")
    for key in ("scan_directory", "report_directory"):
        config[key] = str(PROJECT_ROOT / config[key])
    return config


def get_config_value(key):
    config = load_config()

    return config.get(key)