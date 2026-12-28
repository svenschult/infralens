from automation.dependency_checker import run_dependency_check


def initialize_runtime(enable_ai: bool = False) -> None:
    """Prüft lokale Voraussetzungen ohne Dienststart oder Installation."""
    run_dependency_check()
    if enable_ai is True:
        print("\n[i] KI-Erklärungen benötigen ein bereits laufendes lokales Modell.")
    else:
        print("\n[i] KI ist deaktiviert.")
