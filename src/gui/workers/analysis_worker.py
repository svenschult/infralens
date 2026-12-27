
from PySide6.QtCore import QThread, Signal

from engines.analysis_engine import run_analysis


class AnalysisWorker(QThread):

    analysis_completed = Signal(object)
    analysis_failed = Signal(str)

    def __init__(
        self,
        input_path,
        scan_context,
        enable_nis2=True,
        parent=None, *, snapshot=None
    ):

        super().__init__(parent)

        self.snapshot = snapshot
        self.input_path = input_path
        self.scan_context = scan_context.copy()
        self.enable_nis2 = enable_nis2

    def run(self):

        try:

            analysis = run_analysis(
                input_path=self.input_path,
                snapshot=self.snapshot,
                scan_context=self.scan_context,
                enable_nis2=self.enable_nis2
            )

            if analysis is None:

                self.analysis_failed.emit(
                    "Keine verwertbaren Analysedaten gefunden."
                )

                return

            self.analysis_completed.emit(analysis)

        except OSError:
            self.analysis_failed.emit("Datei nicht lesbar.")

        except Exception as error:

            self.analysis_failed.emit(str(error))
