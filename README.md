# Missão Brasil — Meu Game, Minha Vida

Projeto final da disciplina de Introdução a Algoritmos/Programação, desenvolvido com Python e Pygame, inspirado visualmente em *The World's Hardest Game*.

## Integrantes do grupo

- Luiz Otávio Pereira

## Estrutura do projeto

- `main.py` / `src/jogo.py`: ponto de entrada e gerenciamento de estados/telas da aplicação.
- `src/tela.py`: loop principal das 3 fases, fundos de mapa, mini-histórias entre fases, cronômetro, moedas/chaves, ranking e final alternativo.
- `src/sprites.py`: classes e movimentação/patrulha da **Espiã**, **Soldados** e **Gerente/Diretor**.
- `src/fases.py`: carregamento dos mapas das fases, paredes, posição do HD, lixeira do banheiro e itens coletáveis.
- `src/assets_loader.py`: carregamento de sprites, fundos de fase (`900x700`), imagens de mini-histórias e reprodução de vídeo (`final_alternativo.mp4`) via OpenCV.
- `src/assets/`: imagens de mapas (`mapas/`), sprites (`sprites/`), histórias (`historias/`) e vídeo (`videos/`).
- `data/`: arquivos persistentes (recorde/ranking).
- `tests/`: testes unitários com `pytest`.
- `docs/`: documentação do projeto, incluindo a proposta inicial.

## Descrição do jogo

Em uma narrativa humorística sobre espionagem e inteligência artificial, o jogador controla uma espiã do Exército Brasileiro infiltrada na empresa fictícia **Nvividios**, uma organização norte-coreana focada em IA e tecnologias militares. A operação faz parte do projeto governamental fictício **"Meu Game, Minha Vida"** e consiste em invadir salas e corredores corporativos, desviar de soldados em patrulha e do gerente/diretor, recuperar um HD contendo modelos de IA e descartá-lo no lixo do banheiro ao longo de 3 fases.

## Objetivo do jogador

Encontrar e coletar o HD em cada fase e levá-lo até a lixeira do banheiro sem ser capturado pelos soldados ou pelo gerente, avançando pelas 3 fases até concluir a missão no menor tempo possível. Como objetivo secundário, o jogador pode coletar **5 moedas/chaves** espalhadas pela campanha para desbloquear o **final alternativo**.

## Regras do jogo

- A personagem se movimenta pelo mapa nas quatro direções.
- Colidir com soldados ou com o gerente captura a espiã e reinicia a fase atual (exigindo pegar o HD novamente naquela fase).
- É obrigatório coletar o HD antes de ir até a lixeira do banheiro para concluir a fase.
- A campanha possui 3 fases com mini-histórias estáticas entre elas (com cronômetro pausado durante as transições).
- Coletar as 5 moedas/chaves ao longo da campanha desbloqueia o final alternativo com reprodução de vídeo (`final_alternativo.mp4`).
- O tempo de conclusão é registrado para atualizar o melhor tempo e o ranking.

## Controles

- **W / Seta para cima**: mover para cima
- **S / Seta para baixo**: mover para baixo
- **A / Seta para esquerda**: mover para a esquerda
- **D / Seta para direita**: mover para a direita
- **E / Espaço / Enter / 0**: interagir, confirmar ou avançar nas transições/telas conforme o contexto
- **R / 0**: jogar novamente na tela final
- **ESC**: voltar ao menu ou sair do jogo

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone LINK_DO_REPOSITORIO
cd NOME_DA_PASTA
pip install -r requirements.txt
python main.py
