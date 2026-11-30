import random
import pygame


class Espia:
    def __init__(self, x, y, largura=20, altura=20, velocidade=5, imagem=None):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.velocidade = velocidade
        self.cor = (0, 184, 148)
        self.imagem = imagem

    def mover(self, limite_largura, limite_altura, paredes):
        """Move a Espiã com Setas ou WASD respeitando paredes e bordas."""
        teclas = pygame.key.get_pressed()

        dx = 0
        dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= self.velocidade
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += self.velocidade
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= self.velocidade
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += self.velocidade

        self.rect.x += dx
        for parede in paredes:
            if self.rect.colliderect(parede):
                if dx > 0:
                    self.rect.right = parede.left
                elif dx < 0:
                    self.rect.left = parede.right

        self.rect.y += dy
        for parede in paredes:
            if self.rect.colliderect(parede):
                if dy > 0:
                    self.rect.bottom = parede.top
                elif dy < 0:
                    self.rect.top = parede.bottom

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > limite_largura:
            self.rect.right = limite_largura
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > limite_altura:
            self.rect.bottom = limite_altura

    def desenhar(self, tela):
        if self.imagem is not None:
            tela.blit(self.imagem, self.rect.topleft)
        else:
            pygame.draw.rect(tela, self.cor, self.rect)
            pygame.draw.rect(tela, (0, 0, 0), self.rect, 2)


class InimigoBase:
    def __init__(
        self,
        x,
        y,
        tamanho=24,
        velocidade=3,
        cor=(214, 48, 49),
        area_rect=None,
        imagem=None,
    ):
        self.rect = pygame.Rect(x, y, tamanho, tamanho)
        self.velocidade = velocidade
        self.cor = cor
        self.area_rect = area_rect if area_rect is not None else pygame.Rect(0, 0, 900, 700)
        self.imagem = imagem
        self.destino = None
        self.tempo_bloqueado = 0

    def _ponto_livre(self, px, py, paredes):
        teste = pygame.Rect(px, py, self.rect.width, self.rect.height)
        if not self.area_rect.contains(teste):
            return False
        for parede in paredes:
            if teste.colliderect(parede):
                return False
        return True

    def escolher_novo_destino(self, paredes):
        min_x = self.area_rect.left + 5
        max_x = max(min_x + 1, self.area_rect.right - self.rect.width - 4)
        min_y = self.area_rect.top + 5
        max_y = max(min_y + 1, self.area_rect.bottom - self.rect.height - 4)

        for _ in range(50):
            tx = random.randint(min_x, max_x)
            ty = random.randint(min_y, max_y)
            if self._ponto_livre(tx, ty, paredes):
                self.destino = (tx, ty)
                self.tempo_bloqueado = 0
                return

        self.destino = (self.rect.x, self.rect.y)

    def atualizar(self, limite_largura, limite_altura, paredes):
        if self.destino is None:
            self.escolher_novo_destino(paredes)

        alvo_x, alvo_y = self.destino
        diff_x = alvo_x - self.rect.x
        diff_y = alvo_y - self.rect.y

        if abs(diff_x) <= self.velocidade and abs(diff_y) <= self.velocidade:
            self.escolher_novo_destino(paredes)
            return

        passo_x = 0
        passo_y = 0
        if abs(diff_x) > 1:
            passo_x = self.velocidade if diff_x > 0 else -self.velocidade
        if abs(diff_y) > 1:
            passo_y = self.velocidade if diff_y > 0 else -self.velocidade

        colidiu = False

        if passo_x != 0:
            self.rect.x += passo_x
            for parede in paredes:
                if self.rect.colliderect(parede):
                    if passo_x > 0:
                        self.rect.right = parede.left
                    else:
                        self.rect.left = parede.right
                    colidiu = True

        if passo_y != 0:
            self.rect.y += passo_y
            for parede in paredes:
                if self.rect.colliderect(parede):
                    if passo_y > 0:
                        self.rect.bottom = parede.top
                    else:
                        self.rect.top = parede.bottom
                    colidiu = True

        self.rect.clamp_ip(self.area_rect)
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > limite_largura:
            self.rect.right = limite_largura
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > limite_altura:
            self.rect.bottom = limite_altura

        if colidiu:
            self.tempo_bloqueado += 1
            if self.tempo_bloqueado >= 8:
                self.escolher_novo_destino(paredes)
        else:
            self.tempo_bloqueado = 0

    def desenhar(self, tela):
        raise NotImplementedError


class Soldado(InimigoBase):
    def __init__(self, x, y, velocidade=90, tamanho=24, area_rect=None, imagem=None):
        super().__init__(
            x=x,
            y=y,
            tamanho=tamanho,
            velocidade=velocidade,
            cor=(214, 48, 49),
            area_rect=area_rect,
            imagem=imagem,
        )

    def desenhar(self, tela):
        if self.imagem is not None:
            tela.blit(self.imagem, self.rect.topleft)
        else:
            raio = self.rect.width // 2
            pygame.draw.circle(tela, self.cor, self.rect.center, raio)
            pygame.draw.circle(tela, (0, 0, 0), self.rect.center, raio, 2)


class Gerente(InimigoBase):
    def __init__(self, x, y, velocidade=0, tamanho=20, area_rect=None, imagem=None):
        super().__init__(
            x=x,
            y=y,
            tamanho=tamanho,
            velocidade=velocidade,
            cor=(230, 126, 34),
            area_rect=area_rect,
            imagem=imagem,
        )

    def desenhar(self, tela):
        if self.imagem is not None:
            tela.blit(self.imagem, self.rect.topleft)
        else:
            pygame.draw.rect(tela, self.cor, self.rect, border_radius=4)
            pygame.draw.rect(tela, (0, 0, 0), self.rect, 2, border_radius=4)