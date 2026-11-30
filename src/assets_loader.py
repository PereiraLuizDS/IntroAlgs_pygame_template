"""
ARQUIVO: src/assets_loader.py
RESPONSABILIDADE: Centraliza o carregamento de sprites, fundos de fase,
imagens de mini-histórias entre fases e reprodução do vídeo do final alternativo.
"""
from pathlib import Path
import pygame

try:
    import cv2
    CV2_DISPONIVEL = True
except ImportError:
    cv2 = None
    CV2_DISPONIVEL = False


PASTA_SRC = Path(__file__).resolve().parent
PASTA_ASSETS = PASTA_SRC / "assets"
EXTENSOES_IMAGEM = (".png", ".jpg", ".jpeg", ".webp")
TAMANHO_MOEDA = 18


def _resolver_arquivo_imagem(pasta, nome_base):
    """Retorna o primeiro arquivo existente para nome_base com extensões suportadas."""
    if not pasta.exists():
        return None
    for ext in EXTENSOES_IMAGEM:
        candidato = pasta / f"{nome_base}{ext}"
        if candidato.exists():
            return candidato
    return None


def _remover_fundo_branco(superficie, limiar=235):
    """
    Torna transparentes pixels brancos ou muito claros em imagens sem canal alfa
    (útil para sprites salvos em JPG ou PNG com fundo branco).
    """
    img = superficie.convert_alpha()
    largura, altura = img.get_size()
    img.lock()
    for y in range(altura):
        for x in range(largura):
            r, g, b, a = img.get_at((x, y))
            if a > 0 and r >= limiar and g >= limiar and b >= limiar:
                img.set_at((x, y), (r, g, b, 0))
    img.unlock()
    return img


def _ajustar_proporcao_cobertura(img, largura_alvo, altura_alvo):
    """
    Escala proporcionalmente para cobrir (largura_alvo, altura_alvo) sem distorção
    e recorta o excesso centralizado.
    """
    larg_orig, alt_orig = img.get_size()
    escala = max(largura_alvo / larg_orig, altura_alvo / alt_orig)
    nova_larg = max(1, int(round(larg_orig * escala)))
    nova_alt = max(1, int(round(alt_orig * escala)))
    escalada = pygame.transform.smoothscale(img, (nova_larg, nova_alt))

    x_corte = max(0, (nova_larg - largura_alvo) // 2)
    y_corte = max(0, (nova_alt - altura_alvo) // 2)
    recorte = pygame.Rect(x_corte, y_corte, largura_alvo, altura_alvo)
    return escalada.subsurface(recorte).copy()


def carregar_sprite(nome_base, tamanho, remover_fundo=True):
    """Carrega e redimensiona um sprite da pasta src/assets/sprites/."""
    sprites_dir = PASTA_ASSETS / "sprites"
    caminho = _resolver_arquivo_imagem(sprites_dir, nome_base)
    if caminho is None:
        return None

    img = pygame.image.load(str(caminho))
    if remover_fundo:
        img = _remover_fundo_branco(img)
    else:
        img = img.convert_alpha()

    return pygame.transform.smoothscale(img, tamanho)


def carregar_sprites_jogo():
    """Carrega todos os sprites principais do jogo na escala calibrada."""
    return {
        "espia": carregar_sprite("espia", (34, 34), remover_fundo=True),
        "soldado": carregar_sprite("soldado", (34, 34), remover_fundo=True),
        "gerente": carregar_sprite("gerente", (36, 36), remover_fundo=True),
        "hd": carregar_sprite("hd", (24, 24), remover_fundo=True),
        "moeda": carregar_sprite("moeda", (TAMANHO_MOEDA, TAMANHO_MOEDA), remover_fundo=True),
    }


def carregar_fundo_fase(numero_fase, tamanho_alvo=(900, 700)):
    """
    Carrega a imagem de fundo estilo escritório para a fase informada (1, 2 ou 3)
    e ajusta proporcionalmente para preencher tamanho_alvo sem distorção.
    Retorna None se o arquivo não existir (fallback para tabuleiro).
    """
    mapas_dir = PASTA_ASSETS / "mapas"
    caminho = _resolver_arquivo_imagem(mapas_dir, f"mapa_fase_{numero_fase}")

    if caminho is not None:
        img = pygame.image.load(str(caminho)).convert()
        largura_alvo, altura_alvo = tamanho_alvo
        return _ajustar_proporcao_cobertura(img, largura_alvo, altura_alvo)
    return None


def carregar_imagem_historia(indice_transicao, tamanho_alvo=(820, 390)):
    """
    Carrega a imagem estática da mini-história entre fases:
    indice_transicao=1 -> historia_1_2
    indice_transicao=2 -> historia_2_3
    """
    historias_dir = PASTA_ASSETS / "historias"
    nome_base = f"historia_{indice_transicao}_{indice_transicao + 1}"
    caminho = _resolver_arquivo_imagem(historias_dir, nome_base)

    if caminho is None:
        return None

    img = pygame.image.load(str(caminho)).convert()
    return pygame.transform.smoothscale(img, tamanho_alvo)


def reproduzir_video_final_alternativo(tela, relogio, fps_alvo=60):
    """
    Reproduz src/assets/videos/final_alternativo.mp4 na tela do Pygame usando OpenCV.
    Retorna True se o vídeo foi reproduzido, ou False se indisponível.
    """
    caminho_video = PASTA_ASSETS / "videos" / "final_alternativo.mp4"
    if not CV2_DISPONIVEL or not caminho_video.exists():
        return False

    cap = cv2.VideoCapture(str(caminho_video))
    if not cap.isOpened():
        return False

    largura_tela, altura_tela = tela.get_size()
    fps_video = cap.get(cv2.CAP_PROP_FPS)
    if not fps_video or fps_video <= 1:
        fps_video = 30.0

    acumulador = 0.0
    intervalo_frame = 1.0 / fps_video

    while True:
        dt = relogio.tick(fps_alvo) / 1000.0
        acumulador += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                cap.release()
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_ESCAPE,
                pygame.K_SPACE,
                pygame.K_RETURN,
            ):
                cap.release()
                return True

        if acumulador >= intervalo_frame:
            acumulador %= intervalo_frame
            ok, frame = cap.read()
            if not ok:
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            alt_f, larg_f, _ = frame_rgb.shape
            escala = min(largura_tela / larg_f, altura_tela / alt_f)
            nova_larg = max(1, int(round(larg_f * escala)))
            nova_alt = max(1, int(round(alt_f * escala)))

            frame_redim = cv2.resize(frame_rgb, (nova_larg, nova_alt), interpolation=cv2.INTER_AREA)
            # pygame.surfarray.make_surface espera array no formato (largura, altura, 3)
            superficie_frame = pygame.surfarray.make_surface(frame_redim.swapaxes(0, 1))

            tela.fill((0, 0, 0))
            pos_x = (largura_tela - nova_larg) // 2
            pos_y = (altura_tela - nova_alt) // 2
            tela.blit(superficie_frame, (pos_x, pos_y))
            pygame.display.update()

    cap.release()
    return True