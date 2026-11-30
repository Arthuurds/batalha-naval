"""Menu inicial, tela "Como jogar" e tela de ranking.

O menu é um dicionário com:
- "tela": "menu", "como_jogar" ou "ranking" (qual tela está aberta);
- "selecionada": índice da opção destacada no menu;
- "dificuldade": FACIL ou MEDIO (usada quando o jogador escolhe "Jogar");
- "ranking" e "recorde": dados lidos dos arquivos, para mostrar na tela.
"""

import pygame

from src.config import (
    LARGURA_TELA, ALTURA_TELA, TAMANHO_RANKING,
    BRANCO, CINZA, AMARELO, LARANJA, VERDE, AZUL_FUNDO, AZUL_MAR, AZUL_LINHA, VERMELHO,
    CAMINHO_RANKING, CAMINHO_RECORDE,
)
from src.cpu import FACIL, MEDIO
from src.dados import carregar_ranking, carregar_recorde

NOMES_DIFICULDADE = {FACIL: "Fácil", MEDIO: "Médio"}

# Opções do menu, na ordem em que aparecem
OPCOES = ["jogar", "dificuldade", "ranking", "como_jogar", "sair"]

LARGURA_BOTAO = 320
ALTURA_BOTAO = 44
TOPO_BOTOES = 220
ESPACO_BOTOES = 56

# Texto da tela "Como jogar": lista de tuplas (tipo, texto).
# tipo "titulo" é desenhado em laranja; "texto" em branco; "alerta" em amarelo.
TEXTO_COMO_JOGAR = [
    ("titulo", "OBJETIVO"),
    ("texto", "Afunde os 5 navios da CPU antes que ela afunde os seus, com a maior pontuação."),
    ("titulo", "POSICIONAMENTO"),
    ("texto", "Clique no seu tabuleiro para colocar cada navio. R ou clique direito gira,"),
    ("texto", "A completa automaticamente, BACKSPACE desfaz, D troca a dificuldade, ENTER começa."),
    ("titulo", "BATALHA"),
    ("texto", "Clique em uma casa do tabuleiro inimigo para atirar. Acerto: +10. Afundar: +20."),
    ("texto", "Um tiro por vez: depois é a vez da CPU (Fácil: aleatória; Médio: caça seus navios)."),
    ("texto", "A tecla M liga e desliga o som a qualquer momento."),
    ("titulo", "RADAR IA (o tema do jogo)"),
    ("texto", "A cada turno a IA sugere uma casa (quadrado amarelo) com confiança e motivo."),
    ("texto", "ESPAÇO segue a sugestão. V usa o sonar para conferir antes (3 usos, +1 ao afundar)."),
    ("texto", "Seguir a IA sem conferir e cair na água custa -10 pontos."),
    ("alerta", "A IA é superconfiante: 90% de confiança NÃO significa 90% de acerto."),
    ("texto", "O painel mostra o histórico real dela, e a tela final compara promessa x resultado."),
    ("titulo", "USO RESPONSÁVEL DA IA"),
    ("texto", "Sistemas inteligentes ajudam, mas erram, e uma explicação convincente não é garantia."),
    ("alerta", "Confira resultados importantes, avalie o histórico de acertos e decida você."),
]


# ---------------------------------------------------------------------------
# Lógica do menu (sem desenho)
# ---------------------------------------------------------------------------

def criar_menu(dificuldade=FACIL):
    """Cria o estado do menu, já com o ranking e o recorde lidos dos arquivos."""
    menu = {
        "tela": "menu",
        "selecionada": 0,
        "dificuldade": dificuldade,
        "ranking": [],
        "recorde": 0,
    }
    atualizar_dados(menu)
    return menu


def atualizar_dados(menu):
    """Relê o ranking e o recorde dos arquivos (chamado ao voltar para o menu)."""
    menu["ranking"] = carregar_ranking(CAMINHO_RANKING)
    menu["recorde"] = carregar_recorde(CAMINHO_RECORDE)


def mover_selecao(selecionada, passo, total):
    """Move a opção destacada para cima (-1) ou para baixo (+1), dando a volta nas pontas."""
    return (selecionada + passo) % total


def alternar_dificuldade(dificuldade):
    """Troca Fácil por Médio e vice-versa."""
    if dificuldade == FACIL:
        return MEDIO
    return FACIL


def texto_da_opcao(menu, opcao):
    """Texto mostrado no botão de cada opção."""
    if opcao == "jogar":
        return "Jogar"
    if opcao == "dificuldade":
        return f"Dificuldade: {NOMES_DIFICULDADE[menu['dificuldade']]}"
    if opcao == "ranking":
        return "Ranking"
    if opcao == "como_jogar":
        return "Como jogar"
    return "Sair"


def retangulos_das_opcoes():
    """Retorna a lista de pygame.Rect dos botões, na ordem de OPCOES."""
    retangulos = []
    for i in range(len(OPCOES)):
        ret = pygame.Rect(0, 0, LARGURA_BOTAO, ALTURA_BOTAO)
        ret.midtop = (LARGURA_TELA // 2, TOPO_BOTOES + i * ESPACO_BOTOES)
        retangulos.append(ret)
    return retangulos


def opcao_no_ponto(posicao):
    """Retorna o índice do botão que está na posição (x, y), ou None."""
    for i, ret in enumerate(retangulos_das_opcoes()):
        if ret.collidepoint(posicao):
            return i
    return None


def escolher_opcao(menu):
    """Executa a opção destacada. Retorna "jogar", "sair" ou None."""
    opcao = OPCOES[menu["selecionada"]]
    if opcao == "jogar":
        return "jogar"
    if opcao == "sair":
        return "sair"
    if opcao == "dificuldade":
        menu["dificuldade"] = alternar_dificuldade(menu["dificuldade"])
    elif opcao == "ranking":
        atualizar_dados(menu)
        menu["tela"] = "ranking"
    elif opcao == "como_jogar":
        menu["tela"] = "como_jogar"
    return None


def processar_evento_menu(menu, evento):
    """Trata um evento nas telas do menu. Retorna "jogar", "sair" ou None."""
    # Nas telas "Como jogar" e "Ranking", qualquer tecla de voltar ou clique retorna ao menu.
    if menu["tela"] != "menu":
        voltar = evento.type == pygame.MOUSEBUTTONDOWN or (
            evento.type == pygame.KEYDOWN and
            evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER,
                           pygame.K_BACKSPACE, pygame.K_SPACE))
        if voltar:
            menu["tela"] = "menu"
        return None

    total = len(OPCOES)

    if evento.type == pygame.KEYDOWN:
        if evento.key in (pygame.K_UP, pygame.K_w):
            menu["selecionada"] = mover_selecao(menu["selecionada"], -1, total)
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            menu["selecionada"] = mover_selecao(menu["selecionada"], 1, total)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return escolher_opcao(menu)
        elif evento.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_d):
            menu["dificuldade"] = alternar_dificuldade(menu["dificuldade"])
        elif evento.key == pygame.K_ESCAPE:
            return "sair"

    elif evento.type == pygame.MOUSEMOTION:
        indice = opcao_no_ponto(evento.pos)
        if indice is not None:
            menu["selecionada"] = indice

    elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        indice = opcao_no_ponto(evento.pos)
        if indice is not None:
            menu["selecionada"] = indice
            return escolher_opcao(menu)

    return None


# ---------------------------------------------------------------------------
# Desenho
# ---------------------------------------------------------------------------

def escrever_texto(tela, fonte, texto, cor, x, y, centralizado=False):
    """Desenha um texto na tela (centralizado em x, se pedido)."""
    imagem = fonte.render(texto, True, cor)
    retangulo = imagem.get_rect()
    if centralizado:
        retangulo.midtop = (x, y)
    else:
        retangulo.topleft = (x, y)
    tela.blit(imagem, retangulo)


def desenhar_decoracao(tela):
    """Desenha uma faixa de casas de tabuleiro com alguns tiros, só para enfeitar o menu."""
    tamanho = 24
    inicio_x = LARGURA_TELA // 2 - 6 * tamanho
    marcas = {2: "agua", 4: "acerto", 5: "acerto", 8: "agua", 10: "sugestao"}
    for i in range(12):
        ret = pygame.Rect(inicio_x + i * tamanho, 160, tamanho, tamanho)
        pygame.draw.rect(tela, AZUL_MAR, ret)
        pygame.draw.rect(tela, AZUL_LINHA, ret, 1)
        marca = marcas.get(i)
        if marca == "agua":
            pygame.draw.circle(tela, BRANCO, ret.center, 3)
        elif marca == "acerto":
            pygame.draw.rect(tela, VERMELHO, ret.inflate(-2, -2))
        elif marca == "sugestao":
            pygame.draw.rect(tela, AMARELO, ret, 2)


def desenhar_menu_principal(tela, fontes, menu):
    """Desenha o título e os botões do menu."""
    centro = LARGURA_TELA // 2
    escrever_texto(tela, fontes["grande"], "BATALHA NAVAL", BRANCO, centro, 50, True)
    escrever_texto(tela, fontes["titulo"], "RADAR IA", AMARELO, centro, 105, True)
    escrever_texto(tela, fontes["pequena"], "Confie, mas verifique.", CINZA, centro, 138, True)
    desenhar_decoracao(tela)

    for i, ret in enumerate(retangulos_das_opcoes()):
        selecionada = i == menu["selecionada"]
        pygame.draw.rect(tela, AZUL_MAR if selecionada else AZUL_FUNDO, ret, border_radius=8)
        pygame.draw.rect(tela, AMARELO if selecionada else AZUL_LINHA, ret, 2, border_radius=8)
        cor = AMARELO if selecionada else BRANCO
        escrever_texto(tela, fontes["normal"], texto_da_opcao(menu, OPCOES[i]), cor,
                       ret.centerx, ret.y + 13, True)

    escrever_texto(tela, fontes["pequena"], f"Recorde: {menu['recorde']} pontos", LARANJA,
                   centro, ALTURA_TELA - 58, True)
    escrever_texto(tela, fontes["pequena"],
                   "Setas ou mouse: escolher   |   ENTER ou clique: confirmar   |   ESC: sair",
                   CINZA, centro, ALTURA_TELA - 32, True)


def desenhar_como_jogar(tela, fontes):
    """Desenha a tela com as regras, os controles e a explicação do tema."""
    escrever_texto(tela, fontes["titulo"], "COMO JOGAR", BRANCO, LARGURA_TELA // 2, 18, True)
    y = 62
    for tipo, texto in TEXTO_COMO_JOGAR:
        if tipo == "titulo":
            y += 6
            escrever_texto(tela, fontes["normal"], texto, LARANJA, 40, y)
            y += 24
        else:
            cor = AMARELO if tipo == "alerta" else BRANCO
            escrever_texto(tela, fontes["pequena"], texto, cor, 52, y)
            y += 21
    escrever_texto(tela, fontes["pequena"], "ESC, ENTER ou clique: voltar ao menu", CINZA,
                   LARGURA_TELA // 2, ALTURA_TELA - 30, True)


def desenhar_tela_ranking(tela, fontes, menu):
    """Desenha a tela com os melhores resultados salvos em arquivo."""
    centro = LARGURA_TELA // 2
    escrever_texto(tela, fontes["titulo"], f"RANKING (top {TAMANHO_RANKING})", BRANCO, centro, 40, True)

    if not menu["ranking"]:
        escrever_texto(tela, fontes["normal"], "Ainda não há resultados. Jogue uma partida!",
                       CINZA, centro, 200, True)
    else:
        colunas = [("Pos.", 170), ("Nome", 240), ("Pontos", 420), ("Precisão", 510), ("Nível", 620)]
        for titulo, x in colunas:
            escrever_texto(tela, fontes["normal"], titulo, LARANJA, x, 120)
        for posicao, item in enumerate(menu["ranking"], start=1):
            y = 120 + posicao * 40
            cor = AMARELO if posicao == 1 else BRANCO
            valores = [f"{posicao}º", item["nome"], str(item["pontos"]),
                       f"{item['precisao']}%", item.get("dificuldade", "-")]
            for (_, x), valor in zip(colunas, valores):
                escrever_texto(tela, fontes["normal"], valor, cor, x, y)

    escrever_texto(tela, fontes["normal"], f"Recorde: {menu['recorde']} pontos", VERDE, centro, 420, True)
    escrever_texto(tela, fontes["pequena"], "ESC, ENTER ou clique: voltar ao menu", CINZA,
                   centro, ALTURA_TELA - 30, True)


def desenhar_menu(tela, fontes, menu):
    """Desenha a tela do menu que estiver aberta."""
    tela.fill(AZUL_FUNDO)
    if menu["tela"] == "como_jogar":
        desenhar_como_jogar(tela, fontes)
    elif menu["tela"] == "ranking":
        desenhar_tela_ranking(tela, fontes, menu)
    else:
        desenhar_menu_principal(tela, fontes, menu)
