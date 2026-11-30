"""Efeitos visuais da batalha.

- Último tiro de cada lado: mira ciano "pulsando" nos cantos da casa.
- Navio inimigo afundado: silhueta do casco contornada em laranja.
- Animação curta a cada tiro:
  - água: anéis de onda se abrindo e gotas que sobem e caem;
  - acerto: clarão, bola de fogo, faíscas e fumaça subindo;
  - afundou: tudo isso mais forte, uma onda de choque ao longo do navio
    inteiro e um leve tremor da tela.

- Tecla M: liga e desliga o som do jogo, com um aviso no canto da tela.

As funções de cálculo (tempo da animação, partículas, limites do navio) não
usam Pygame e são testadas com pytest. As funções desenhar_* usam Pygame.
"""

import math
import random

import pygame

from src.config import TAMANHO_CASA, BRANCO, CIANO, LARANJA, VERMELHO, AMARELO, CINZA, LARGURA_TELA

# Quanto tempo (ms) dura a animação de cada tipo de tiro.
DURACOES = {"agua": 650, "acerto": 750, "afundou": 1100}
DURACAO_ANIMACAO_MS = DURACOES["acerto"]
DURACAO_TREMOR_MS = 300
PERIODO_PULSO_MS = 900          # tempo de uma "respiração" da mira do último tiro
GRAVIDADE = 2.2                 # quanto as gotas e faíscas caem (casas por segundo²)


# ---------------------------------------------------------------------------
# Cálculos (funções puras)
# ---------------------------------------------------------------------------

def registrar_tiro(casa, resultado, agora):
    """Cria o dicionário que guarda o último tiro de um lado."""
    return {"casa": casa, "resultado": resultado, "momento": agora}


def duracao_do_efeito(resultado):
    """Duração da animação conforme o resultado do tiro."""
    return DURACOES.get(resultado, DURACAO_ANIMACAO_MS)


def progresso_animacao(momento, agora, duracao=DURACAO_ANIMACAO_MS):
    """Retorna quanto da animação já passou (0.0 a 1.0), ou None se ela acabou."""
    if agora < momento:
        return 0.0
    passou = agora - momento
    if passou >= duracao:
        return None
    return passou / duracao


def pulso(agora, periodo=PERIODO_PULSO_MS):
    """Valor que sobe e desce suavemente entre 0 e 1 (para a mira "respirar")."""
    return (1 - math.cos(2 * math.pi * (agora % periodo) / periodo)) / 2


def criar_particulas(semente, quantidade, velocidade_min, velocidade_max, para_cima=False):
    """Sorteia as partículas de uma animação.

    Usa uma semente fixa (casa + momento do tiro), então a cada quadro as
    mesmas partículas são recalculadas, sem precisar guardar estado.
    Cada partícula é uma tupla (direção x, direção y, velocidade, tamanho).
    """
    gerador = random.Random(semente)
    particulas = []
    for _ in range(quantidade):
        if para_cima:
            angulo = gerador.uniform(math.radians(-150), math.radians(-30))
        else:
            angulo = gerador.uniform(0, 2 * math.pi)
        velocidade = gerador.uniform(velocidade_min, velocidade_max)
        tamanho = gerador.uniform(1.5, 3.5)
        particulas.append((math.cos(angulo), math.sin(angulo), velocidade, tamanho))
    return particulas


def posicao_particula(particula, tempo_s, gravidade=GRAVIDADE):
    """Deslocamento (em casas) de uma partícula depois de tempo_s segundos, com gravidade."""
    dx, dy, velocidade, _ = particula
    x = dx * velocidade * tempo_s
    y = dy * velocidade * tempo_s + gravidade * tempo_s ** 2 / 2
    return x, y


def semente_do_tiro(ultimo):
    """Semente das partículas: muda a cada tiro, mas é a mesma em todos os quadros dele."""
    linha, coluna = ultimo["casa"]
    return linha * 1000 + coluna * 10 + ultimo["momento"]


def deslocamento_tremor(momento, agora, intensidade=4, duracao=DURACAO_TREMOR_MS):
    """Quanto a tela treme (dx, dy) logo depois de um navio afundar; (0, 0) quando acaba."""
    progresso = progresso_animacao(momento, agora, duracao)
    if progresso is None:
        return 0, 0
    forca = intensidade * (1 - progresso)
    fase = (agora - momento) / 25
    return round(math.sin(fase * 2.1) * forca), round(math.cos(fase * 1.7) * forca)


def limites_do_navio(casas):
    """Retorna (linha_min, coluna_min, linha_max, coluna_max) das casas de um navio."""
    linhas = [linha for linha, _ in casas]
    colunas = [coluna for _, coluna in casas]
    return min(linhas), min(colunas), max(linhas), max(colunas)


def navios_afundados(tabuleiro):
    """Lista as casas de cada navio que já afundou no tabuleiro."""
    afundados = []
    for navio in tabuleiro["navios"]:
        if len(navio["acertos"]) == navio["tamanho"]:
            afundados.append(navio["casas"])
    return afundados


def navio_da_casa(tabuleiro, casa):
    """Retorna as casas do navio que ocupa a casa, ou None se for água."""
    for navio in tabuleiro["navios"]:
        if casa in navio["casas"]:
            return navio["casas"]
    return None


# ---------------------------------------------------------------------------
# Desenho
# ---------------------------------------------------------------------------

def centro_da_casa(origem, casa):
    """Centro (x, y) de uma casa em pixels."""
    linha, coluna = casa
    return (origem[0] + coluna * TAMANHO_CASA + TAMANHO_CASA // 2,
            origem[1] + linha * TAMANHO_CASA + TAMANHO_CASA // 2)


def retangulo_das_casas(origem, casas):
    """Retorna o pygame.Rect que cobre todas as casas de um navio."""
    linha_min, coluna_min, linha_max, coluna_max = limites_do_navio(casas)
    x = origem[0] + coluna_min * TAMANHO_CASA
    y = origem[1] + linha_min * TAMANHO_CASA
    largura = (coluna_max - coluna_min + 1) * TAMANHO_CASA
    altura = (linha_max - linha_min + 1) * TAMANHO_CASA
    return pygame.Rect(x, y, largura, altura)


def circulo_transparente(tela, cor, centro, raio, opacidade, espessura=0):
    """Desenha um círculo com transparência (0 = invisível, 255 = opaco)."""
    raio = int(raio)
    if raio <= 0 or opacidade <= 0:
        return
    camada = pygame.Surface((raio * 2 + 2, raio * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(camada, (*cor, int(opacidade)), (raio + 1, raio + 1), raio, espessura)
    tela.blit(camada, (centro[0] - raio - 1, centro[1] - raio - 1))


def desenhar_contorno_afundados(tela, tabuleiro, origem):
    """Desenha a silhueta do casco de cada navio afundado, contornada em laranja."""
    for casas in navios_afundados(tabuleiro):
        ret = retangulo_das_casas(origem, casas).inflate(-6, -6)
        raio = min(ret.width, ret.height) // 2
        sombra = pygame.Surface(ret.size, pygame.SRCALPHA)
        pygame.draw.rect(sombra, (0, 0, 0, 90), sombra.get_rect(), border_radius=raio)
        tela.blit(sombra, ret.topleft)
        pygame.draw.rect(tela, LARANJA, ret, 3, border_radius=raio)


def desenhar_ultimo_tiro(tela, ultimo, origem, agora=0):
    """Destaca a casa do último tiro com uma mira ciano que "respira" nos cantos."""
    if ultimo is None:
        return
    linha, coluna = ultimo["casa"]
    ret = pygame.Rect(origem[0] + coluna * TAMANHO_CASA, origem[1] + linha * TAMANHO_CASA,
                      TAMANHO_CASA, TAMANHO_CASA)
    folga = round(1 + 3 * pulso(agora))
    ret = ret.inflate(folga * 2, folga * 2)
    perna = 9
    for canto, (sx, sy) in ((ret.topleft, (1, 1)), (ret.topright, (-1, 1)),
                            (ret.bottomleft, (1, -1)), (ret.bottomright, (-1, -1))):
        x, y = canto
        x -= 1 if sx < 0 else 0
        y -= 1 if sy < 0 else 0
        pygame.draw.line(tela, CIANO, (x, y), (x + perna * sx, y), 3)
        pygame.draw.line(tela, CIANO, (x, y), (x, y + perna * sy), 3)


def desenhar_respingo(tela, centro, progresso, semente):
    """Água: anéis de onda achatados (perspectiva) e gotas que sobem e caem."""
    for atraso in (0.0, 0.25):
        p = progresso - atraso
        if p <= 0:
            continue
        largura = int(8 + p * TAMANHO_CASA * 1.6)
        altura = max(4, largura // 2)
        anel = pygame.Surface((largura + 4, altura + 4), pygame.SRCALPHA)
        pygame.draw.ellipse(anel, (*BRANCO, int(220 * (1 - p))), anel.get_rect().inflate(-2, -2), 2)
        tela.blit(anel, (centro[0] - largura // 2 - 2, centro[1] - altura // 2 - 2))

    tempo_s = progresso * duracao_do_efeito("agua") / 1000
    for particula in criar_particulas(semente, 10, 1.2, 2.6, para_cima=True):
        x, y = posicao_particula(particula, tempo_s, gravidade=6.0)
        if y > 0.4:
            continue            # a gota já voltou para a água
        ponto = (centro[0] + x * TAMANHO_CASA, centro[1] + y * TAMANHO_CASA)
        circulo_transparente(tela, (170, 220, 255), ponto, particula[3], 230 * (1 - progresso))


def desenhar_explosao(tela, centro, progresso, semente, forca=1.0):
    """Acerto: clarão branco, bola de fogo, faíscas e fumaça subindo."""
    if progresso < 0.12:
        circulo_transparente(tela, BRANCO, centro, TAMANHO_CASA * 0.9 * forca,
                             200 * (1 - progresso / 0.12))

    fogo = 1 - abs(min(progresso / 0.55, 1) * 2 - 1)        # cresce e encolhe
    raio = 4 + fogo * TAMANHO_CASA * 0.55 * forca
    circulo_transparente(tela, VERMELHO, centro, raio + 4, 160 * fogo)
    circulo_transparente(tela, LARANJA, centro, raio, 230 * fogo)
    circulo_transparente(tela, AMARELO, centro, raio * 0.55, 255 * fogo)

    tempo_s = progresso * DURACOES["acerto"] / 1000
    for particula in criar_particulas(semente, int(12 * forca), 1.5, 3.5 * forca):
        x, y = posicao_particula(particula, tempo_s)
        ponto = (centro[0] + x * TAMANHO_CASA, centro[1] + y * TAMANHO_CASA)
        cor = AMARELO if particula[3] < 2.5 else LARANJA
        circulo_transparente(tela, cor, ponto, particula[3] * (1 - progresso * 0.5),
                             255 * (1 - progresso))

    for i, particula in enumerate(criar_particulas(semente + 1, 4, 0.3, 0.6, para_cima=True)):
        p = progresso - 0.2 - i * 0.05
        if p <= 0:
            continue
        x, y = posicao_particula(particula, p, gravidade=0)
        ponto = (centro[0] + x * TAMANHO_CASA, centro[1] + y * TAMANHO_CASA - p * 20)
        circulo_transparente(tela, (90, 90, 100), ponto, 5 + p * 12, 120 * (1 - p))


def desenhar_onda_de_choque(tela, origem, casas, progresso):
    """Afundou: anel que se abre a partir do navio inteiro, mais faíscas em cada casa."""
    ret = retangulo_das_casas(origem, casas)
    abertura = int(progresso * TAMANHO_CASA)
    camada = pygame.Surface((ret.width + abertura * 2 + 8, ret.height + abertura * 2 + 8),
                            pygame.SRCALPHA)
    forma = camada.get_rect().inflate(-4, -4)
    pygame.draw.rect(camada, (*LARANJA, int(230 * (1 - progresso))), forma, 3,
                     border_radius=min(forma.width, forma.height) // 2)
    tela.blit(camada, (ret.x - abertura - 4, ret.y - abertura - 4))


def desenhar_animacao(tela, ultimo, origem, agora, tabuleiro=None):
    """Desenha a animação curta do último tiro, conforme o resultado."""
    if ultimo is None:
        return
    resultado = ultimo["resultado"]
    progresso = progresso_animacao(ultimo["momento"], agora, duracao_do_efeito(resultado))
    if progresso is None:
        return

    centro = centro_da_casa(origem, ultimo["casa"])
    semente = semente_do_tiro(ultimo)

    if resultado == "agua":
        desenhar_respingo(tela, centro, progresso, semente)
        return

    if resultado == "afundou" and tabuleiro is not None:
        casas = navio_da_casa(tabuleiro, ultimo["casa"])
        if casas:
            desenhar_onda_de_choque(tela, origem, casas, progresso)
            for i, casa in enumerate(casas):
                atraso = i * 0.06
                if progresso > atraso:
                    desenhar_explosao(tela, centro_da_casa(origem, casa),
                                      min(1.0, (progresso - atraso) / 0.7), semente + i, 0.8)
            return

    desenhar_explosao(tela, centro, min(1.0, progresso * DURACOES[resultado] / DURACOES["acerto"]),
                      semente, 1.3 if resultado == "afundou" else 1.0)


def aplicar_tremor(tela, ultimos, agora):
    """Faz a tela tremer um pouco logo depois de algum navio afundar."""
    for ultimo in ultimos:
        if ultimo is not None and ultimo["resultado"] == "afundou":
            dx, dy = deslocamento_tremor(ultimo["momento"], agora)
            if dx or dy:
                tela.scroll(dx, dy)
                return


# ---------------------------------------------------------------------------
# Som ligado/desligado (tecla M)
#
# O estado do som é um dicionário {"ligado": True/False}. Ele fica fora da
# partida, então continua igual no menu e entre uma partida e outra.
# Os sons em si continuam no src/sons.py; aqui só decidimos se eles tocam.
# ---------------------------------------------------------------------------

def criar_audio(ligado=True):
    """Cria o estado do som (começa ligado)."""
    return {"ligado": ligado}


def eh_tecla_de_som(evento):
    """Indica se o evento é a tecla M sendo apertada."""
    return evento.type == pygame.KEYDOWN and evento.key == pygame.K_m


def alternar_som(audio):
    """Liga ou desliga o som. Ao desligar, corta o que estiver tocando.

    Retorna o novo estado (True = ligado).
    """
    audio["ligado"] = not audio["ligado"]
    if not audio["ligado"]:
        parar_sons()
    return audio["ligado"]


def parar_sons():
    """Para todos os sons que estão tocando (não faz nada se o mixer não existir)."""
    try:
        if pygame.mixer.get_init():
            pygame.mixer.stop()
    except Exception:
        pass


def descartar_se_mudo(audio, pendentes):
    """Com o som desligado, joga fora os sons pedidos pela partida (nada toca)."""
    if not audio["ligado"]:
        pendentes.clear()


def texto_do_som(audio):
    """Texto do aviso no canto da tela."""
    if audio["ligado"]:
        return "Som: ligado (M)"
    return "Som: desligado (M)"


def desenhar_indicador_som(tela, fonte, audio):
    """Escreve no canto superior direito se o som está ligado ou desligado."""
    cor = CINZA if audio["ligado"] else VERMELHO
    imagem = fonte.render(texto_do_som(audio), True, cor)
    retangulo = imagem.get_rect()
    retangulo.topright = (LARGURA_TELA - 10, 8)
    tela.blit(imagem, retangulo)
