# chess_analyzer/run.py

from controllers.AnalysisController import AnalysisController

if __name__ == "__main__":
    # O Controller lê as configurações do arquivo config/config.py
    controller = AnalysisController()
    controller.run_analysis()
