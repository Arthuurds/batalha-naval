"""Sons do jogo, gerados por código (sem arquivos externos).

Cada som é montado em camadas, como numa mesa de som:
- ruído filtrado (grave = estrondo, agudo = estalo ou respingo);
- tons que deslizam de frequência (o "tum" do canhão, o gemido do navio);
- envelopes que fazem o som começar rápido e sumir aos poucos;
- um eco curto nas explosões, para dar sensação de espaço.

As funções de geração trabalham com listas de números e não usam Pygame,
então podem ser testadas com pytest. Só carregar_sons() e tocar() usam o
mixer do Pygame.

Se o som falhar (computador sem placa de som, mixer indisponível, formato
diferente), carregar_sons() devolve um dicionário vazio e tocar() não faz
nada: o jogo continua funcionando, só que em silêncio.
"""

import math
import random
from array import array

import pygame

from src.config import CAMINHO_SOM_LA_ELE

TAXA_PADRAO = 44100          # amostras por segundo
VOLUME_MAXIMO = 32767        # maior valor de uma amostra de 16 bits

# Nomes dos sons usados no jogo.
NOMES_SONS = ("tiro", "agua", "acerto", "afundou", "vitoria", "derrota")

# Notas usadas nas músicas curtas de vitória e derrota (frequência em Hz).
NOTAS = {
    "C4": 261.63, "E4": 329.63, "F4": 349.23, "F#4": 369.99, "G4": 392.00,
    "C5": 523.25, "E5": 659.25, "G5": 783.99, "C6": 1046.50,
}


# ---------------------------------------------------------------------------
# Peças básicas (funções puras, testáveis)
# ---------------------------------------------------------------------------

def quantidade(duracao_ms, taxa):
    """Quantas amostras cabem em duracao_ms."""
    return int(taxa * duracao_ms / 1000)


def silencio(duracao_ms, taxa=TAXA_PADRAO):
    """Retorna uma lista de amostras zeradas com a duração pedida."""
    return [0] * quantidade(duracao_ms, taxa)


def ruido(duracao_ms, taxa=TAXA_PADRAO, gerador=random):
    """Ruído branco (chiado), com valores entre -1 e 1."""
    return [gerador.uniform(-1, 1) for _ in range(quantidade(duracao_ms, taxa))]


def passa_baixa(sinal, corte_inicial, corte_final=None, taxa=TAXA_PADRAO):
    """Filtro passa-baixa: deixa só os graves (o corte pode deslizar no tempo).

    Ruído com passa-baixa vira estrondo; com o corte caindo, o som "abafa".
    """
    if corte_final is None:
        corte_final = corte_inicial
    total = max(1, len(sinal))
    saida = []
    y = 0.0
    for i, x in enumerate(sinal):
        corte = corte_inicial + (corte_final - corte_inicial) * i / total
        a = 1 - math.exp(-2 * math.pi * corte / taxa)
        y += a * (x - y)
        saida.append(y)
    return saida


def passa_alta(sinal, corte, taxa=TAXA_PADRAO):
    """Filtro passa-alta: tira os graves e deixa o "estalo" agudo."""
    graves = passa_baixa(sinal, corte, taxa=taxa)
    return [x - g for x, g in zip(sinal, graves)]


def envelope(sinal, ataque_ms, queda_ms, taxa=TAXA_PADRAO):
    """Aplica volume: sobe em ataque_ms e depois cai de forma exponencial.

    queda_ms é o tempo para o volume cair a cerca de 1/3.
    """
    ataque = max(1, quantidade(ataque_ms, taxa))
    queda = max(1, quantidade(queda_ms, taxa))
    saida = []
    for i, x in enumerate(sinal):
        if i < ataque:
            volume = i / ataque
        else:
            volume = math.exp(-(i - ataque) / queda)
        saida.append(x * volume)
    return saida


def tom(freq_inicial, freq_final, duracao_ms, harmonicos=(1.0,), vibrato=0.0,
        taxa=TAXA_PADRAO):
    """Tom que desliza de freq_inicial para freq_final.

    harmonicos dá o "timbre": (1.0,) é um seno puro; (1.0, 0.5, 0.25) soa
    mais cheio, como um instrumento de sopro. vibrato faz a nota tremer.
    """
    total = quantidade(duracao_ms, taxa)
    soma_pesos = sum(harmonicos)
    saida = []
    fase = 0.0
    for i in range(total):
        t = i / taxa
        freq = freq_inicial + (freq_final - freq_inicial) * i / max(1, total)
        if vibrato:
            freq *= 1 + vibrato * math.sin(2 * math.pi * 5.5 * t)
        fase += 2 * math.pi * freq / taxa
        valor = 0.0
        for ordem, peso in enumerate(harmonicos, start=1):
            valor += peso * math.sin(fase * ordem)
        saida.append(valor / soma_pesos)
    return saida


def gerar_tom(freq_inicial, freq_final, duracao_ms, volume=0.5, ruido=0.0,
              taxa=TAXA_PADRAO, gerador=random):
    """Tom simples já convertido para amostras de 16 bits (mistura opcional de chiado)."""
    sinal = tom(freq_inicial, freq_final, duracao_ms, taxa=taxa)
    if ruido:
        sinal = [s * (1 - ruido) + gerador.uniform(-1, 1) * ruido for s in sinal]
    sinal = envelope(sinal, 5, duracao_ms / 3, taxa)
    return para_amostras(sinal, volume)


def eco(sinal, atraso_ms, intensidade, repeticoes=3, taxa=TAXA_PADRAO):
    """Soma cópias atrasadas e mais fracas do som (sensação de espaço)."""
    atraso = quantidade(atraso_ms, taxa)
    saida = list(sinal) + [0.0] * (atraso * repeticoes)
    for r in range(1, repeticoes + 1):
        ganho = intensidade ** r
        for i, x in enumerate(sinal):
            saida[i + atraso * r] += x * ganho
    return saida


def somar(*camadas, taxa=TAXA_PADRAO):
    """Soma camadas (listas de números). Cada camada pode vir como (inicio_ms, sinal, ganho)."""
    partes = []
    for camada in camadas:
        if isinstance(camada, tuple):
            partes.append(camada)
        else:
            partes.append((0, camada, 1.0))
    fim = max(quantidade(inicio, taxa) + len(sinal) for inicio, sinal, _ in partes)
    saida = [0.0] * fim
    for inicio, sinal, ganho in partes:
        deslocamento = quantidade(inicio, taxa)
        for i, x in enumerate(sinal):
            saida[deslocamento + i] += x * ganho
    return saida


def para_amostras(sinal, volume):
    """Normaliza o sinal (pico = volume) e converte para inteiros de 16 bits."""
    pico = max((abs(x) for x in sinal), default=0.0)
    if pico == 0:
        return [0] * len(sinal)
    escala = volume * VOLUME_MAXIMO / pico
    return limitar_amostras([int(x * escala) for x in sinal])


def misturar(*sons):
    """Soma vários sons já em amostras (o resultado tem o tamanho do maior)."""
    tamanho = max(len(som) for som in sons)
    resultado = [0] * tamanho
    for som in sons:
        for i, amostra in enumerate(som):
            resultado[i] += amostra
    return limitar_amostras(resultado)


def limitar_amostras(amostras):
    """Garante que nenhuma amostra passe do limite de 16 bits."""
    return [max(-VOLUME_MAXIMO, min(VOLUME_MAXIMO, a)) for a in amostras]


# ---------------------------------------------------------------------------
# Os sons do jogo
# ---------------------------------------------------------------------------

def som_tiro(taxa, gerador):
    """Disparo de canhão: estalo agudo + "tum" grave que cai rápido."""
    estalo = envelope(passa_alta(ruido(60, taxa, gerador), 1500, taxa), 1, 12, taxa)
    tum = envelope(tom(130, 45, 220, harmonicos=(1.0, 0.3), taxa=taxa), 2, 60, taxa)
    sopro = envelope(passa_baixa(ruido(250, taxa, gerador), 900, 300, taxa), 3, 70, taxa)
    return somar(estalo, (0, tum, 0.9), (0, sopro, 0.6), taxa=taxa)


def bolhas(quantas, inicio_ms, espalhar_ms, taxa, gerador):
    """Bolhinhas: notas curtas que sobem de tom, em momentos aleatórios."""
    camadas = []
    for _ in range(quantas):
        freq = gerador.uniform(500, 900)
        bolha = envelope(tom(freq, freq * 1.8, 60, taxa=taxa), 2, 18, taxa)
        camadas.append((inicio_ms + gerador.uniform(0, espalhar_ms), bolha, 0.25))
    return camadas


def som_agua(taxa, gerador):
    """Respingo: chiado que abafa (filtro fechando) + bolhas."""
    respingo = envelope(passa_baixa(ruido(600, taxa, gerador), 5000, 400, taxa), 8, 160, taxa)
    batida = envelope(tom(220, 90, 120, taxa=taxa), 2, 30, taxa)
    return somar(respingo, (0, batida, 0.4), *bolhas(5, 80, 300, taxa, gerador), taxa=taxa)


def explosao(duracao_ms, queda_ms, taxa, gerador):
    """Explosão: estrondo grave + estalos de detritos + sub-grave."""
    estrondo = envelope(passa_baixa(ruido(duracao_ms, taxa, gerador), 1400, 120, taxa),
                        4, queda_ms, taxa)
    sub = envelope(tom(75, 30, duracao_ms, taxa=taxa), 3, queda_ms * 0.8, taxa)
    estalos = [0.0] * quantidade(duracao_ms, taxa)
    for _ in range(int(duracao_ms / 25)):
        posicao = int(gerador.uniform(0, 0.6) * len(estalos))
        for i in range(min(40, len(estalos) - posicao)):
            estalos[posicao + i] += gerador.uniform(-1, 1) * math.exp(-i / 8)
    return somar(estrondo, (0, sub, 0.8), (0, estalos, 0.25), taxa=taxa)


def som_acerto(taxa, gerador):
    """Acerto: explosão média com eco curto."""
    return eco(explosao(700, 180, taxa, gerador), 110, 0.3, 2, taxa)


def som_afundou(taxa, gerador):
    """Navio afundado: duas explosões, o casco "gemendo" para baixo e bolhas no fim."""
    primeira = explosao(900, 250, taxa, gerador)
    segunda = explosao(1100, 350, taxa, gerador)
    gemido = envelope(tom(180, 70, 1200, harmonicos=(1.0, 0.6, 0.3), vibrato=0.03, taxa=taxa),
                      150, 500, taxa)
    camadas = [primeira, (260, segunda, 0.9), (300, gemido, 0.35)]
    camadas += bolhas(8, 900, 600, taxa, gerador)
    return eco(somar(*camadas, taxa=taxa), 140, 0.25, 2, taxa)


def nota(freq, duracao_ms, taxa, queda_ms=None):
    """Uma nota com timbre de metal (fundamental + harmônicos)."""
    if queda_ms is None:
        queda_ms = duracao_ms * 0.8
    som = tom(freq, freq, duracao_ms, harmonicos=(1.0, 0.45, 0.25, 0.12), vibrato=0.004, taxa=taxa)
    return envelope(som, 12, queda_ms, taxa)


def som_vitoria(taxa, gerador):
    """Fanfarra curta: três notas subindo e um acorde final de Dó maior."""
    camadas = [
        (0, nota(NOTAS["C5"], 140, taxa), 1.0),
        (130, nota(NOTAS["E5"], 140, taxa), 1.0),
        (260, nota(NOTAS["G5"], 140, taxa), 1.0),
    ]
    for freq in ("C5", "E5", "G5", "C6"):
        camadas.append((400, nota(NOTAS[freq], 900, taxa, 400), 0.6))
    return eco(somar(*camadas, taxa=taxa), 120, 0.2, 2, taxa)


def som_derrota(taxa, gerador):
    """Quatro notas descendo devagar (\"wah wah wah waaah\"), a última tremendo."""
    camadas = []
    inicio = 0
    for nome_nota, duracao in (("G4", 330), ("F#4", 330), ("F4", 330), ("E4", 1000)):
        freq = NOTAS[nome_nota]
        som = tom(freq, freq * 0.97, duracao, harmonicos=(1.0, 0.5, 0.3, 0.15),
                  vibrato=0.02 if duracao > 500 else 0.006, taxa=taxa)
        camadas.append((inicio, envelope(som, 25, duracao * 0.6, taxa), 1.0))
        inicio += duracao - 20
    return somar(*camadas, taxa=taxa)


def definir_sons(taxa=TAXA_PADRAO, gerador=random):
    """Cria todos os sons do jogo. Retorna um dicionário nome -> lista de amostras.

    Os sons de resultado (água, acerto, afundou) começam com um pequeno silêncio,
    para tocarem logo depois do som do tiro, e vitória/derrota esperam a
    explosão do último tiro terminar.
    """
    espera_tiro = silencio(110, taxa)
    espera_fim = silencio(500, taxa)
    return {
        "tiro": para_amostras(som_tiro(taxa, gerador), 0.55),
        "agua": espera_tiro + para_amostras(som_agua(taxa, gerador), 0.45),
        "acerto": espera_tiro + para_amostras(som_acerto(taxa, gerador), 0.7),
        "afundou": espera_tiro + para_amostras(som_afundou(taxa, gerador), 0.75),
        "vitoria": espera_fim + para_amostras(som_vitoria(taxa, gerador), 0.45),
        "derrota": espera_fim + para_amostras(som_derrota(taxa, gerador), 0.45),
    }


def amostras_para_bytes(amostras, canais=1):
    """Converte as amostras em bytes de 16 bits (repete cada amostra em cada canal)."""
    dados = array("h", amostras)
    if canais > 1:
        repetidas = array("h", [0]) * (len(dados) * canais)
        for canal in range(canais):
            repetidas[canal::canais] = dados
        dados = repetidas
    return dados.tobytes()


# ---------------------------------------------------------------------------
# Mixer do Pygame (com proteção contra falhas)
# ---------------------------------------------------------------------------

def carregar_sons():
    """Prepara os sons no mixer do Pygame.

    Retorna um dicionário nome -> pygame.mixer.Sound. Se qualquer coisa falhar,
    retorna um dicionário vazio e o jogo segue sem som.
    """
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        taxa, tamanho, canais = pygame.mixer.get_init()
        if tamanho != -16:
            return {}       # formato de áudio diferente do que geramos
        sons = {}
        for nome, amostras in definir_sons(taxa).items():
            sons[nome] = pygame.mixer.Sound(buffer=amostras_para_bytes(amostras, canais))
        carregar_som_de_arquivo(sons, "la_ele", CAMINHO_SOM_LA_ELE)
        return sons
    except Exception:
        # Qualquer erro de áudio (sem dispositivo, driver, memória...) desliga o som.
        return {}


def carregar_som_de_arquivo(sons, nome, caminho):
    """Carrega um som de um arquivo (ex.: .mp3) no dicionário. Se falhar, segue sem ele."""
    try:
        sons[nome] = pygame.mixer.Sound(caminho)
    except Exception:
        pass


def tocar(sons, nome):
    """Toca um som pelo nome. Não faz nada se o som não existir ou falhar."""
    som = sons.get(nome)
    if som is None:
        return
    try:
        som.play()
    except Exception:
        pass


def tocar_pendentes(sons, pendentes):
    """Toca os sons que a partida pediu neste quadro e esvazia a lista."""
    for nome in pendentes:
        tocar(sons, nome)
    pendentes.clear()
