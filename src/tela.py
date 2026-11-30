"""
ARQUIVO: src/tela.py
RESPONSABILIDADE: Tela principal da partida.
Gerencia o loop das 3 fases, fundos de mapa por fase, sprites de personagens/itens,
mini-histórias entre fases, cronômetro pausável, moedas do final alternativo
e reprodução de vídeo no final alternativo.
"""
from sys import exit
import pygame
from pygame.locals import QUIT
from sprites import Soldado, Gerente, Espia
from fases import FASES_MAPA, carregar_mapa
from assets_loader import (
    TAMANHO_MOEDA,
    carregar_sprites_jogo,
    carregar_imagem_historia,
    carregar_fundo_fase,
    reproduzir_video_final_alternativo,
)

# =====================================================================
# 1. INICIALIZAÇÃO E CONFIGURAÇÕES DA JANELA
# =====================================================================
pygame.init()

LARGURA = 1200
ALTURA = 700
FPS = 60

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Missão Brasil - Meu Game, Minha Vida")
relogio = pygame.time.Clock()

# =====================================================================
# 2. CORES E FONTES
# =====================================================================
BRANCO = (255, 255, 255)
AZUL_BEBE = (173, 216, 230)
PRETO = (0, 0, 0)
CINZA_BORDA = (80, 80, 80)
CINZA_PAREDE = (55, 65, 81)
VERDE_DESTAQUE = (0, 184, 148)
AMARELO_OURO = (253, 203, 110)
AZUL_HD = (9, 132, 227)
ROXO_LIXEIRA = (139, 92, 246)
DOURADO_MOEDA = (250, 204, 21)

fonte_titulo = pygame.font.SysFont("arial", 22, bold=True)
fonte_valor = pygame.font.SysFont("arial", 18)
fonte_aviso = pygame.font.SysFont("arial", 20, bold=True)
fonte_final = pygame.font.SysFont("arial", 38, bold=True)

# =====================================================================
# 3. DIMENSÕES DO TABULEIRO E DO PAINEL LATERAL
# =====================================================================
TAMANHO_QUADRADO = 10

COLUNAS = (LARGURA // TAMANHO_QUADRADO) - 30
LINHAS = ALTURA // TAMANHO_QUADRADO

INICIO_PAINEL_X = COLUNAS * TAMANHO_QUADRADO  # 900px
LARGURA_PAINEL = LARGURA - INICIO_PAINEL_X    # 300px

TOTAL_MOEDAS_CAMPANHA = 5
melhor_tempo_segundos = None
ranking_tempos = []
SPRITES = carregar_sprites_jogo()
FUNDOS_FASES = [
    carregar_fundo_fase(1, (INICIO_PAINEL_X, ALTURA)),
    carregar_fundo_fase(2, (INICIO_PAINEL_X, ALTURA)),
    carregar_fundo_fase(3, (INICIO_PAINEL_X, ALTURA)),
]


# =====================================================================
# 4. FUNÇÕES AUXILIARES E DE DESENHO
# =====================================================================
def formatar_tempo(segundos_totais):
    total_int = max(0, int(segundos_totais))
    minutos = total_int // 60
    segundos = total_int % 60
    return f"{minutos:02d}:{segundos:02d}"


def desenhar_tabuleiro():
    for linha in range(LINHAS):
        for coluna in range(COLUNAS):
            cor = BRANCO if (linha + coluna) % 2 == 0 else AZUL_BEBE
            pos_x = coluna * TAMANHO_QUADRADO
            pos_y = linha * TAMANHO_QUADRADO
            pygame.draw.rect(tela, cor, (pos_x, pos_y, TAMANHO_QUADRADO, TAMANHO_QUADRADO))


def desenhar_caixa_info(y, altura_caixa, titulo, valor, extra_linhas=None):
    margem = 20
    largura_caixa = LARGURA_PAINEL - (margem * 2)
    x_caixa = INICIO_PAINEL_X + margem

    retangulo = pygame.Rect(x_caixa, y, largura_caixa, altura_caixa)
    pygame.draw.rect(tela, CINZA_BORDA, retangulo, 2, border_radius=6)

    texto_titulo = fonte_titulo.render(titulo, True, AZUL_BEBE)
    texto_valor = fonte_valor.render(valor, True, BRANCO)
    tela.blit(texto_titulo, (x_caixa + 12, y + 8))
    tela.blit(texto_valor, (x_caixa + 12, y + 38))

    if extra_linhas:
        offset_y = 66
        for linha_texto in extra_linhas:
            render_linha = fonte_valor.render(linha_texto, True, BRANCO)
            tela.blit(render_linha, (x_caixa + 12, y + offset_y))
            offset_y += 26


def desenhar_painel_estatisticas(
    fase_atual=1,
    total_fases=3,
    status_missao="Pegue o HD",
    moedas_coletadas=0,
    nome_player="---",
    tempo="00:00",
    melhor_tempo="---",
    ranking=None,
):
    desenhar_caixa_info(
        y=20,
        altura_caixa=70,
        titulo=f"Fase {fase_atual}/{total_fases}:",
        valor=f"{nome_player} | {status_missao}",
    )
    desenhar_caixa_info(
        y=110,
        altura_caixa=70,
        titulo="Tempo:",
        valor=f"{tempo}  ({moedas_coletadas}/{TOTAL_MOEDAS_CAMPANHA} moedas)",
    )
    desenhar_caixa_info(
        y=200,
        altura_caixa=80,
        titulo="Melhor (Até o momento):",
        valor=melhor_tempo,
    )

    linhas_rank = []
    if ranking:
        for idx, t_seg in enumerate(ranking[:5], start=1):
            linhas_rank.append(f"{idx}. {formatar_tempo(t_seg)}")
    else:
        linhas_rank.append("1. ---")

    desenhar_caixa_info(
        y=300,
        altura_caixa=380,
        titulo="Rank Geral:",
        valor=linhas_rank[0],
        extra_linhas=linhas_rank[1:],
    )


def criar_inimigos_da_fase(indice_fase):
    if indice_fase == 0:
        return [
            Soldado(x=300, y=100, velocidade=3, area_rect=pygame.Rect(270, 25, 500,500 ), imagem=SPRITES["soldado"]),
            Soldado(x=420, y=300, velocidade=3, area_rect=pygame.Rect(270, 240, 500, 500), imagem=SPRITES["soldado"]),
            Soldado(x=340, y=540, velocidade=4, area_rect=pygame.Rect(240, 470, 500, 500), imagem=SPRITES["soldado"]),
            Gerente(x=740, y=90,  velocidade=2, area_rect=pygame.Rect(670, 15, 500, 800), imagem=SPRITES["gerente"]),
        ]
    elif indice_fase == 1:
        return [
            Soldado(x=260, y=120, velocidade=4, area_rect=pygame.Rect(215, 20, 200, 650), imagem=SPRITES["soldado"]),
            Soldado(x=480, y=280, velocidade=4, area_rect=pygame.Rect(435, 230, 195, 200), imagem=SPRITES["soldado"]),
            Soldado(x=520, y=520, velocidade=4, area_rect=pygame.Rect(215, 460, 415, 210), imagem=SPRITES["soldado"]),
            Gerente(x=740, y=100, velocidade=2, area_rect=pygame.Rect(655, 15, 225, 195), imagem=SPRITES["gerente"]),
        ]
    else:
        return [
            Soldado(x=250, y=100, velocidade=4, area_rect=pygame.Rect(195, 20, 255, 150), imagem=SPRITES["soldado"]),
            Soldado(x=300, y=290, velocidade=5, area_rect=pygame.Rect(195, 200, 255, 265), imagem=SPRITES["soldado"]),
            Soldado(x=520, y=310, velocidade=4, area_rect=pygame.Rect(475, 200, 180, 265), imagem=SPRITES["soldado"]),
            Gerente(x=740, y=240, velocidade=2, area_rect=pygame.Rect(675, 175, 205, 175), imagem=SPRITES["gerente"]),
        ]


def carregar_estado_fase(indice_fase):
    dados = carregar_mapa(FASES_MAPA[indice_fase], TAMANHO_QUADRADO)
    pos_inicial = dados["inicio_espia"] or (80, 100)
    espia = Espia(*pos_inicial, imagem=SPRITES["espia"])
    inimigos = criar_inimigos_da_fase(indice_fase)

    # Ajusta o rect das moedas para acompanhar TAMANHO_MOEDA
    moedas = []
    for m_rect in dados["chaves"]:
        moedas.append(pygame.Rect(m_rect.x, m_rect.y, TAMANHO_MOEDA, TAMANHO_MOEDA))

    return {
        "paredes": dados["paredes"],
        "hd_rect": dados["hd_rect"],
        "lixeira_rect": dados["lixeira_rect"],
        "moedas": moedas,
        "pos_inicial": pos_inicial,
        "espia": espia,
        "inimigos": inimigos,
        "hd_coletado": False,
    }


def executar_mini_historia(indice_transicao):
    """
    Exibe uma mini-história com imagem estática entre fases (cronômetro não avança).
    indice_transicao: 1 (após Fase 1) ou 2 (após Fase 2).
    """
    if indice_transicao == 1:
        titulo_hist = "RELATÓRIO DE CAMPO — FASE 1 CONCLUÍDA"
        texto_hist = "O HD da recepção foi pro lixo! Agora a Nvividios reforçou o laboratório de IA."
    else:
        titulo_hist = "RELATÓRIO DE CAMPO — FASE 2 CONCLUÍDA"
        texto_hist = "Falta só o núcleo de engenharia reversa. Cuidado redobrado com os guardas!"

    imagem_hist = carregar_imagem_historia(indice_transicao, tamanho_alvo=(820, 390))

    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_0,
                pygame.K_SPACE,
                pygame.K_RETURN,
            ):
                return

        tela.fill((18, 22, 28))

        lbl_titulo = fonte_titulo.render(titulo_hist, True, AMARELO_OURO)
        tela.blit(lbl_titulo, (600 - lbl_titulo.get_width() // 2, 24))

        if imagem_hist is not None:
            tela.blit(imagem_hist, (600 - imagem_hist.get_width() // 2, 70))
        else:
            caixa_placeholder = pygame.Rect(190, 70, 820, 390)
            pygame.draw.rect(tela, CINZA_BORDA, caixa_placeholder, 2, border_radius=8)
            sem_img = fonte_valor.render(
                f"Imagem estática: assets/historias/historia_{indice_transicao}_{indice_transicao + 1}.png",
                True,
                AZUL_BEBE,
            )
            tela.blit(sem_img, (600 - sem_img.get_width() // 2, 250))

        lbl_texto = fonte_aviso.render(texto_hist, True, BRANCO)
        lbl_continuar = fonte_valor.render(
            "Pressione ESPAÇO, ENTER ou 0 para continuar para a próxima fase",
            True,
            VERDE_DESTAQUE,
        )

        tela.blit(lbl_texto, (600 - lbl_texto.get_width() // 2, 485))
        tela.blit(lbl_continuar, (600 - lbl_continuar.get_width() // 2, 545))

        pygame.display.update()
        relogio.tick(FPS)


def tela_vitoria_campanha(tempo_final_seg, moedas_coletadas):
    """Exibe o final normal ou dispara o vídeo do final alternativo."""
    final_alternativo = moedas_coletadas >= TOTAL_MOEDAS_CAMPANHA
    video_exibido = False

    if final_alternativo:
        video_exibido = reproduzir_video_final_alternativo(tela, relogio, FPS)

    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_0 or event.key == pygame.K_r:
                    return "JOGAR"
                if event.key == pygame.K_ESCAPE:
                    return "MENU"

        tela.fill((20, 25, 30))

        if final_alternativo:
            msg_titulo = fonte_final.render("FINAL ALTERNATIVO DESBLOQUEADO!", True, DOURADO_MOEDA)
            msg_sub = fonte_aviso.render(
                f"Todas as {TOTAL_MOEDAS_CAMPANHA} moedas coletadas! Operação 'Meu Game, Minha Vida' histórica!",
                True,
                BRANCO,
            )
            if not video_exibido:
                msg_extra = fonte_valor.render(
                    "(Coloque o vídeo em src/assets/videos/final_alternativo.mp4 e instale opencv-python para exibir)",
                    True,
                    AZUL_BEBE,
                )
                tela.blit(msg_extra, (600 - msg_extra.get_width() // 2, 360))
        else:
            msg_titulo = fonte_final.render("MISSÃO CUMPRIDA!", True, AMARELO_OURO)
            msg_sub = fonte_aviso.render(
                "Os modelos de IA da Nvividios foram descartados no lixo do banheiro!",
                True,
                BRANCO,
            )

        msg_proj = fonte_aviso.render(
            f"Tempo: {formatar_tempo(tempo_final_seg)} | Moedas: {moedas_coletadas}/{TOTAL_MOEDAS_CAMPANHA}",
            True,
            VERDE_DESTAQUE,
        )
        msg_acao = fonte_valor.render(
            "Pressione 0 ou R para jogar novamente | ESC para o menu",
            True,
            AZUL_BEBE,
        )

        tela.blit(msg_titulo, (600 - msg_titulo.get_width() // 2, 160))
        tela.blit(msg_sub, (600 - msg_sub.get_width() // 2, 235))
        tela.blit(msg_proj, (600 - msg_proj.get_width() // 2, 295))
        tela.blit(msg_acao, (600 - msg_acao.get_width() // 2, 430))

        pygame.display.update()
        relogio.tick(FPS)


# =====================================================================
# 5. LOOP PRINCIPAL DO JOGO
# =====================================================================
def executar_tela_jogo():
    global melhor_tempo_segundos, ranking_tempos

    indice_fase = 0
    total_fases = len(FASES_MAPA)
    estado = carregar_estado_fase(indice_fase)
    moedas_coletadas_total = 0
    tempo_decorrido = 0.0
    aviso_temporario = ""
    frames_aviso = 0

    while True:
        dt = relogio.tick(FPS) / 1000.0
        tempo_decorrido += dt

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()

        espia = estado["espia"]
        inimigos = estado["inimigos"]
        paredes = estado["paredes"]
        hd_rect = estado["hd_rect"]
        lixeira_rect = estado["lixeira_rect"]
        moedas = estado["moedas"]
        pos_inicial = estado["pos_inicial"]
        hd_coletado = estado["hd_coletado"]

        espia.mover(INICIO_PAINEL_X, ALTURA, paredes)

        for inimigo in inimigos:
            inimigo.atualizar(INICIO_PAINEL_X, ALTURA, paredes)

        if any(espia.rect.colliderect(inimigo.rect) for inimigo in inimigos):
            espia.rect.topleft = pos_inicial
            estado["hd_coletado"] = False
            aviso_temporario = "Capturado! Fase reiniciada."
            frames_aviso = 90
            continue

        if not hd_coletado and hd_rect is not None and espia.rect.colliderect(hd_rect):
            estado["hd_coletado"] = True
            aviso_temporario = "HD de IA roubado! Leve até a lixeira do banheiro!"
            frames_aviso = 120

        for moeda in moedas[:]:
            if espia.rect.colliderect(moeda):
                moedas.remove(moeda)
                moedas_coletadas_total += 1
                aviso_temporario = f"Moeda coletada! ({moedas_coletadas_total}/{TOTAL_MOEDAS_CAMPANHA})"
                frames_aviso = 85

        if lixeira_rect is not None and espia.rect.colliderect(lixeira_rect):
            if estado["hd_coletado"]:
                if indice_fase + 1 < total_fases:
                    executar_mini_historia(indice_fase + 1)
                    indice_fase += 1
                    estado = carregar_estado_fase(indice_fase)
                    aviso_temporario = f"Fase {indice_fase + 1} iniciada!"
                    frames_aviso = 120
                    relogio.tick(FPS)
                    continue
                else:
                    if melhor_tempo_segundos is None or tempo_decorrido < melhor_tempo_segundos:
                        melhor_tempo_segundos = tempo_decorrido
                    ranking_tempos.append(tempo_decorrido)
                    ranking_tempos.sort()
                    return tela_vitoria_campanha(tempo_decorrido, moedas_coletadas_total)
            else:
                aviso_temporario = "Pegue o HD primeiro antes de ir para a lixeira!"
                frames_aviso = 75

        if frames_aviso > 0:
            frames_aviso -= 1
            if frames_aviso == 0:
                aviso_temporario = ""

        tela.fill(PRETO)
        fundo_atual = FUNDOS_FASES[indice_fase] if indice_fase < len(FUNDOS_FASES) else None
        if fundo_atual is not None:
            tela.blit(fundo_atual, (0, 0))
        else:
            desenhar_tabuleiro()

        for parede in paredes:
            pygame.draw.rect(tela, CINZA_PAREDE, parede)

        if lixeira_rect is not None:
            pygame.draw.rect(tela, ROXO_LIXEIRA, lixeira_rect)

        for moeda in moedas:
            if SPRITES["moeda"] is not None:
                tela.blit(SPRITES["moeda"], moeda.topleft)
            else:
                pygame.draw.circle(tela, DOURADO_MOEDA, moeda.center, moeda.width // 2)

        if not estado["hd_coletado"] and hd_rect is not None:
            if SPRITES["hd"] is not None:
                tela.blit(
                    pygame.transform.smoothscale(SPRITES["hd"], (hd_rect.width, hd_rect.height)),
                    hd_rect.topleft,
                )
            else:
                pygame.draw.rect(tela, AZUL_HD, hd_rect, border_radius=4)

        for inimigo in inimigos:
            inimigo.desenhar(tela)

        espia.desenhar(tela)

        if aviso_temporario:
            texto_aviso = fonte_aviso.render(aviso_temporario, True, AMARELO_OURO)
            fundo_aviso = pygame.Rect(
                450 - texto_aviso.get_width() // 2 - 12,
                16,
                texto_aviso.get_width() + 24,
                34,
            )
            pygame.draw.rect(tela, (20, 25, 30), fundo_aviso, border_radius=6)
            pygame.draw.rect(tela, AMARELO_OURO, fundo_aviso, 2, border_radius=6)
            tela.blit(texto_aviso, (450 - texto_aviso.get_width() // 2, 22))

        status_texto = "Leve ao lixo!" if estado["hd_coletado"] else "Pegue o HD"
        melhor_texto = formatar_tempo(melhor_tempo_segundos) if melhor_tempo_segundos is not None else "---"
        desenhar_painel_estatisticas(
            fase_atual=indice_fase + 1,
            total_fases=total_fases,
            status_missao=status_texto,
            moedas_coletadas=moedas_coletadas_total,
            tempo=formatar_tempo(tempo_decorrido),
            melhor_tempo=melhor_texto,
            ranking=ranking_tempos,
        )

        pygame.display.update()
