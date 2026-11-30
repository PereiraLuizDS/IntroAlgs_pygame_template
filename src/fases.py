import pygame

LARGURA_GRADE = 90
ALTURA_GRADE = 70
TAMANHO_PADRAO = 10


def _criar_grade_vazia():
    return [["." for _ in range(LARGURA_GRADE)] for _ in range(ALTURA_GRADE)]


def _borda_externa(grade):
    for c in range(LARGURA_GRADE):
        grade[0][c] = "#"
        grade[ALTURA_GRADE - 1][c] = "#"
    for r in range(ALTURA_GRADE):
        grade[r][0] = "#"
        grade[r][LARGURA_GRADE - 1] = "#"


def _parede_h(grade, r, c_ini, c_fim):
    for c in range(c_ini, c_fim + 1):
        if 0 <= r < ALTURA_GRADE and 0 <= c < LARGURA_GRADE:
            grade[r][c] = "#"


def _parede_v(grade, c, r_ini, r_fim):
    for r in range(r_ini, r_fim + 1):
        if 0 <= r < ALTURA_GRADE and 0 <= c < LARGURA_GRADE:
            grade[r][c] = "#"


def _abrir_passagem_h(grade, r, c_ini, c_fim):
    for c in range(c_ini, c_fim + 1):
        if 0 <= r < ALTURA_GRADE and 0 <= c < LARGURA_GRADE:
            grade[r][c] = "."


def _abrir_passagem_v(grade, c, r_ini, r_fim):
    for r in range(r_ini, r_fim + 1):
        if 0 <= r < ALTURA_GRADE and 0 <= c < LARGURA_GRADE:
            grade[r][c] = "."


def _montar_fase_1():
    """Fase 1: Recepção e Sala do Gerente -> Banheiro da Nvividios."""
    g = _criar_grade_vazia()
    _borda_externa(g)

    # Divisórias principais em corredores amplos
    _parede_v(g, 40, 1, 52)
    _abrir_passagem_v(g, 26, 22, 29)

    _parede_v(g, 58, 17, 68)
    _abrir_passagem_v(g, 58, 38, 45)

    _parede_h(g, 22, 26, 58)
    _abrir_passagem_h(g, 22, 40, 46)

    # Sala do Gerente (canto superior direito) com porta inferior
    _parede_h(g, 10, 66, 88)
    _parede_v(g, 2, 1, 20)
    _abrir_passagem_h(g, 30, 74, 80)

    # Banheiro + Lixeira (canto inferior esquerdo) com porta superior
    _parede_h(g, 52, 1, 22)
    _parede_v(g, 22, 52, 68)
    _abrir_passagem_h(g, 52, 9, 15)

    # Espiã, HD, Lixeira e 2 chaves iniciais
    g[10][8] = "E"
    g[8][76] = "H"
    g[60][10] = "L"
    g[34][42] = "K"
    g[62][74] = "K"

    return ["".join(linha) for linha in g]


def _montar_fase_2():
    """Fase 2: Laboratório de IA com zigue-zague e sala do gerente central-direita."""
    g = _criar_grade_vazia()
    _borda_externa(g)

    # Corredores em zigue-zague
    _parede_v(g, 10, 14, 68)
    _abrir_passagem_v(g, 20, 30, 37)

    _parede_v(g, 42, 1, 54)
    _abrir_passagem_v(g, 42, 14, 21)

    _parede_h(g, 44, 42, 88)
    _abrir_passagem_h(g, 44, 54, 60)

    # Sala do Gerente (superior direita)
    _parede_h(g, 22, 64, 88)
    _parede_v(g, 64, 1, 22)
    _abrir_passagem_v(g, 64, 10, 16)

    # Banheiro + Lixeira (inferior direita)
    _parede_h(g, 54, 64, 88)
    _parede_v(g, 64, 54, 68)
    _abrir_passagem_h(g, 54, 72, 78)

    g[58][8] = "E"
    g[10][75] = "H"
    g[61][75] = "L"
    g[8][31] = "K"
    g[32][52] = "K"

    return ["".join(linha) for linha in g]


def _montar_fase_3():
    """Fase 3: Núcleo de Engenharia Reversa da Nvividios (mais estreita e exigente)."""
    g = _criar_grade_vazia()
    _borda_externa(g)

    # Blocos de contenção com gargalos
    _parede_v(g, 18, 1, 46)
    _abrir_passagem_v(g, 18, 25, 30)

    _parede_h(g, 18, 18, 62)
    _abrir_passagem_h(g, 18, 36, 41)

    _parede_h(g, 48, 18, 66)
    _abrir_passagem_h(g, 48, 28, 33)

    _parede_v(g, 46, 18, 48)
    _abrir_passagem_v(g, 46, 31, 36)

    # Sala do Gerente (meio-direita)
    _parede_h(g, 16, 66, 88)
    _parede_h(g, 36, 66, 88)
    _parede_v(g, 66, 16, 36)
    _abrir_passagem_v(g, 66, 24, 29)

    # Banheiro + Lixeira (canto inferior esquerdo)
    _parede_h(g, 54, 1, 16)
    _parede_v(g, 16, 54, 68)
    _abrir_passagem_h(g, 54, 6, 11)

    g[8][8] = "E"
    g[25][76] = "H"
    g[61][8] = "L"
    g[32][30] = "K"

    return ["".join(linha) for linha in g]


FASES_MAPA = [
    _montar_fase_1(),
    _montar_fase_2(),
    _montar_fase_3(),
]


def carregar_mapa(linhas_mapa, tamanho_quadrado=TAMANHO_PADRAO):
    paredes = []
    inicio_espia = None
    hd_rect = None
    lixeira_rect = None
    chaves = []

    for linha_idx, linha in enumerate(linhas_mapa):
        if len(linha) != LARGURA_GRADE:
            raise ValueError(
                f"Linha {linha_idx} tem {len(linha)} colunas; esperado {LARGURA_GRADE}."
            )
        for col_idx, caractere in enumerate(linha):
            x = col_idx * tamanho_quadrado
            y = linha_idx * tamanho_quadrado

            if caractere == "#":
                paredes.append(pygame.Rect(x, y, tamanho_quadrado, tamanho_quadrado))
            elif caractere == "E":
                inicio_espia = (x, y)
            elif caractere == "H":
                hd_rect = pygame.Rect(x, y, tamanho_quadrado * 2, tamanho_quadrado * 2)
            elif caractere == "L":
                lixeira_rect = pygame.Rect(x, y, tamanho_quadrado * 2, tamanho_quadrado * 2)
            elif caractere == "K":
                chaves.append(pygame.Rect(x, y, tamanho_quadrado, tamanho_quadrado))

    return {
        "paredes": paredes,
        "inicio_espia": inicio_espia,
        "hd_rect": hd_rect,
        "lixeira_rect": lixeira_rect,
        "chaves": chaves,
    }