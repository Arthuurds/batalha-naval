"""Assistente de IA simulado (mecânica temática do jogo).

Tema: confiabilidade de sistemas inteligentes.
A cada turno, o "Radar IA" sugere uma casa do tabuleiro inimigo e mostra um
percentual de confiança. A sugestão NÃO é sempre correta:

- confiança mais alta indica uma chance um pouco maior de acerto, mas
- a IA é "superconfiante": o percentual mostrado é sempre MAIOR do que a
  chance real de acerto. Uma sugestão com 90% pode errar com frequência.

O jogador precisa decidir se confia, se confere com o sonar (usos limitados)
ou se ignora a sugestão. O histórico de acertos da IA fica visível na tela
(transparência), para o jogador avaliar o sistema com base em resultados.

Não há IA real aqui: a "decisão" é simulada com sorteio e condicionais,
como o enunciado permite.
"""

import random

from src.funcoes import limitar_valor
from src.tabuleiro import casas_sem_tiro, tem_navio, casa_de_navio_afundado, dentro_do_tabuleiro

CONFIANCA_MINIMA = 50   # menor percentual de confiança que a IA exibe
CONFIANCA_MAXIMA = 95   # maior percentual de confiança que a IA exibe
CONFIANCA_MEDIA = (CONFIANCA_MINIMA + CONFIANCA_MAXIMA) / 2

# Faixas de confiança usadas no relatório de confiabilidade (tupla: nome, mínimo, máximo)
FAIXAS_CONFIANCA = [
    ("50-69%", 50, 69),
    ("70-84%", 70, 84),
    ("85-95%", 85, 95),
]

# Textos que a IA usa para explicar a sugestão (transparência)
MOTIVO_VIZINHA = "vizinha de um acerto seu"
MOTIVO_INEXPLORADA = "região ainda não explorada"
MOTIVO_VARREDURA = "padrão de varredura"


def chance_real_de_acerto(chance_media, confianca):
    """Calcula a chance REAL de a sugestão estar certa a partir da confiança exibida.

    A chance real fica em torno de chance_media e sobe ou desce 1 ponto
    percentual para cada ponto de confiança acima ou abaixo da média.
    Exemplo com chance_media = 0.45: confiança 95% -> chance real de 0.675;
    confiança 50% -> chance real de 0.225. O resultado fica entre 0 e 1.
    """
    chance = chance_media + (confianca - CONFIANCA_MEDIA) / 100
    return limitar_valor(chance, 0.0, 1.0)


def gerar_sugestao(tabuleiro_inimigo, chance_acerto, gerador=random):
    """Gera uma sugestão de tiro do assistente de IA.

    chance_acerto é a chance MÉDIA de a IA acertar (configurada em config.py).

    Retorna um dicionário com:
    - "casa": tupla (linha, coluna) sugerida;
    - "correta": True se realmente há navio na casa (o jogador não vê isso);
    - "confianca": percentual exibido na tela;
    - "verificada": se o jogador já conferiu a sugestão com o sonar.
    Retorna None se não houver casas disponíveis.
    """
    livres = casas_sem_tiro(tabuleiro_inimigo)
    if not livres:
        return None

    com_navio = []
    sem_navio = []
    for linha, coluna in livres:
        if tem_navio(tabuleiro_inimigo, linha, coluna):
            com_navio.append((linha, coluna))
        else:
            sem_navio.append((linha, coluna))

    # 1. A IA "anuncia" uma confiança.
    confianca = gerador.randint(CONFIANCA_MINIMA, CONFIANCA_MAXIMA)

    # 2. Sorteia se, desta vez, a IA vai acertar, usando a chance REAL.
    vai_acertar = gerador.random() < chance_real_de_acerto(chance_acerto, confianca)

    if vai_acertar and com_navio:
        casa = gerador.choice(com_navio)
    elif sem_navio:
        casa = gerador.choice(sem_navio)
    else:
        casa = gerador.choice(com_navio)

    return {
        "casa": casa,
        "correta": tem_navio(tabuleiro_inimigo, casa[0], casa[1]),
        "confianca": confianca,
        "verificada": False,
        "motivo": explicar_sugestao(tabuleiro_inimigo, casa),
    }


def explicar_sugestao(tabuleiro_inimigo, casa):
    """Gera a explicação que a IA mostra junto com a sugestão.

    A explicação descreve a casa usando só o que o jogador já pode ver
    (os próprios tiros). Ela ajuda a entender a sugestão, mas NÃO garante que
    a IA está certa: uma explicação convincente também pode estar errada.
    - perto de um acerto em navio que ainda não afundou -> MOTIVO_VIZINHA;
    - nenhum tiro nas casas ao redor (3x3) -> MOTIVO_INEXPLORADA;
    - caso contrário -> MOTIVO_VARREDURA.
    """
    linha, coluna = casa

    for dl, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        l, c = linha + dl, coluna + dc
        if not dentro_do_tabuleiro(tabuleiro_inimigo, l, c):
            continue
        acertou_aqui = (l, c) in tabuleiro_inimigo["tiros"] and tem_navio(tabuleiro_inimigo, l, c)
        if acertou_aqui and not casa_de_navio_afundado(tabuleiro_inimigo, l, c):
            return MOTIVO_VIZINHA

    for dl in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (linha + dl, coluna + dc) in tabuleiro_inimigo["tiros"]:
                return MOTIVO_VARREDURA
    return MOTIVO_INEXPLORADA


def verificar_sugestao(sugestao, verificacoes_restantes):
    """Usa o sonar para conferir a sugestão.

    Retorna uma tupla (resultado, verificacoes_restantes), em que resultado é:
    - "sem_sugestao": não há sugestão para verificar;
    - "ja_verificada": a sugestão já foi conferida (não gasta sonar);
    - "sem_sonar": acabaram as verificações;
    - "confirmada": há navio na casa sugerida;
    - "desmentida": a casa sugerida é água.
    """
    if sugestao is None:
        return "sem_sugestao", verificacoes_restantes
    if sugestao["verificada"]:
        return "ja_verificada", verificacoes_restantes
    if verificacoes_restantes <= 0:
        return "sem_sonar", verificacoes_restantes

    sugestao["verificada"] = True
    if sugestao["correta"]:
        return "confirmada", verificacoes_restantes - 1
    return "desmentida", verificacoes_restantes - 1


def sonar_apos_tiro(resultado, verificacoes, maximo):
    """Recompensa: afundar um navio devolve 1 uso de sonar, sem passar do máximo."""
    if resultado == "afundou":
        return min(verificacoes + 1, maximo)
    return verificacoes


# ---------------------------------------------------------------------------
# Histórico da IA (transparência): quantas sugestões já se mostraram certas
# ---------------------------------------------------------------------------

def criar_historico_ia():
    """Cria o histórico vazio de sugestões cujo resultado já foi revelado.

    Além do total, guarda os resultados separados por faixa de confiança,
    para o relatório de confiabilidade da tela final.
    """
    faixas = {}
    for nome, _, _ in FAIXAS_CONFIANCA:
        faixas[nome] = {"reveladas": 0, "corretas": 0}
    return {"reveladas": 0, "corretas": 0, "faixas": faixas}


def faixa_de_confianca(confianca):
    """Retorna o nome da faixa ("50-69%", "70-84%" ou "85-95%") de um percentual."""
    for nome, minimo, maximo in FAIXAS_CONFIANCA:
        if minimo <= confianca <= maximo:
            return nome
    if confianca < FAIXAS_CONFIANCA[0][1]:
        return FAIXAS_CONFIANCA[0][0]
    return FAIXAS_CONFIANCA[-1][0]


def registrar_revelacao(historico, correta, confianca=None):
    """Registra uma sugestão cujo resultado o jogador descobriu (por tiro ou sonar).

    Se a confiança for informada, conta também na faixa correspondente.
    """
    historico["reveladas"] += 1
    if correta:
        historico["corretas"] += 1

    if confianca is not None:
        faixa = historico["faixas"][faixa_de_confianca(confianca)]
        faixa["reveladas"] += 1
        if correta:
            faixa["corretas"] += 1


def relatorio_por_faixa(historico):
    """Lista o desempenho real da IA em cada faixa de confiança.

    Retorna uma lista de tuplas (faixa, reveladas, corretas, taxa), em que taxa
    é o percentual de acerto ou None quando não há sugestões naquela faixa.
    """
    relatorio = []
    for nome, _, _ in FAIXAS_CONFIANCA:
        dados = historico["faixas"][nome]
        if dados["reveladas"] == 0:
            taxa = None
        else:
            taxa = round(dados["corretas"] * 100 / dados["reveladas"])
        relatorio.append((nome, dados["reveladas"], dados["corretas"], taxa))
    return relatorio


def taxa_acerto_ia(historico):
    """Percentual de acerto da IA nas sugestões reveladas, ou None se ainda não há dados."""
    if historico["reveladas"] == 0:
        return None
    return round(historico["corretas"] * 100 / historico["reveladas"])
