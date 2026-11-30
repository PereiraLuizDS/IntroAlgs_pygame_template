"""
ARQUIVO: src/jogo.py
RESPONSABILIDADE: Arquivo principal (Ponto de entrada do jogo).
Controla o fluxo de estados entre a tela de Menu (Inicio.py) e a tela da Partida (tela.py).
"""
from pathlib import Path
import sys

PASTA_SRC = Path(__file__).resolve().parent
if str(PASTA_SRC) not in sys.path:
    sys.path.insert(0, str(PASTA_SRC))

from Inicio import executar_tela_menu
from tela import executar_tela_jogo, tela, relogio


# =====================================================================
# 1. GERENCIADOR DE ESTADOS DO JOGO
# =====================================================================
def iniciar_sistema():
    estado_atual = "MENU"

    while True:
        if estado_atual == "MENU":
            estado_atual = executar_tela_menu(tela, relogio)
        elif estado_atual == "JOGAR":
            estado_atual = executar_tela_jogo()
        else:
            estado_atual = "MENU"


if __name__ == "__main__":
    iniciar_sistema()