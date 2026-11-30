"""Loop principal do jogo: eventos, atualização do estado e desenho na tela."""

import pygame

from src.config import (
    LARGURA_TELA, ALTURA_TELA, FPS, TITULO_JOGO,
    TAMANHO_TABULEIRO, TAMANHO_CASA, ORIGEM_JOGADOR, ORIGEM_CPU, LETRAS, FROTA,
    CHANCE_ACERTO_IA, VERIFICACOES_POR_PARTIDA,
    PONTOS_ACERTO, PONTOS_AFUNDAR, PENALIDADE_IA_ERRADA, ESPERA_CPU_MS,
    BRANCO, CINZA, AZUL_MAR, AZUL_LINHA, AZUL_FUNDO, CINZA_NAVIO,
    VERMELHO, VERMELHO_ESCURO, AMARELO, VERDE, LARANJA, VERDE_PREVIA, VERMELHO_PREVIA,
    CAMINHO_RECORDE, CAMINHO_RANKING, TAMANHO_RANKING,
)
from src.tabuleiro import (
    criar_tabuleiro, posicionar_frota_aleatoria, atirar, frota_destruida,
    navios_restantes, tem_navio, casa_de_navio_afundado,
    criar_posicionamento, posicionamento_concluido, navio_atual, girar_navio,
    previa_posicionamento, confirmar_posicionamento, desfazer_posicionamento,
    completar_aleatorio,
)
from src.assistente import (
    gerar_sugestao, verificar_sugestao, sonar_apos_tiro,
    criar_historico_ia, registrar_revelacao, taxa_acerto_ia, relatorio_por_faixa,
)
from src.cpu import escolher_tiro, FACIL, MEDIO
from src.funcoes import (
    calcular_pontos, pontos_do_tiro, pixel_para_casa, nome_da_casa, calcular_precisao,
    limpar_nome,
)
from src.menu import (
    criar_menu, processar_evento_menu, desenhar_menu, atualizar_dados, NOMES_DIFICULDADE,
)
from src.dados import (
    salvar_recorde, carregar_recorde,
    carregar_ranking, salvar_ranking, entra_no_ranking, inserir_no_ranking,
)
from src.sons import carregar_sons, tocar_pendentes
from src.efeitos import (
    registrar_tiro, desenhar_contorno_afundados, desenhar_ultimo_tiro, desenhar_animacao,
    aplicar_tremor,
    criar_audio, eh_tecla_de_som, alternar_som, descartar_se_mudo, desenhar_indicador_som,
)

TAMANHO_MAXIMO_NOME = 12


# ---------------------------------------------------------------------------
# Estado da partida
# ---------------------------------------------------------------------------

def novo_estado(recorde, dificuldade=FACIL):
    """Cria o dicionário com todo o estado de uma nova partida.

    A partida começa na fase de posicionamento: o jogador coloca seus navios
    (a frota da CPU já é posicionada aleatoriamente).
    """
    tab_jogador = criar_tabuleiro()
    tab_cpu = criar_tabuleiro()
    posicionar_frota_aleatoria(tab_cpu, FROTA)

    estado = {
        "tab_jogador": tab_jogador,
        "tab_cpu": tab_cpu,
        "vez": "posicionando",       # "posicionando", "jogador", "cpu" ou "fim"
        "posicionamento": criar_posicionamento(FROTA),
        "dificuldade": dificuldade,  # FACIL ou MEDIO (tecla D na fase de posicionamento)
        "resultado": None,           # "vitoria" ou "derrota" quando a partida acaba
        "momento_cpu": 0,            # instante (ms) em que a CPU vai atirar
        "sugestao": None,            # sugestão atual do Radar IA
        "verificacoes": VERIFICACOES_POR_PARTIDA,
        "casas_desmentidas": set(),  # casas que o sonar mostrou serem água
        "casas_confirmadas": set(),  # casas que o sonar mostrou terem navio
        "pontos": 0,
        "recorde": recorde,
        "novo_recorde": False,
        "mensagem": "Posicione sua frota no tabuleiro da esquerda.",
        "mensagem_cpu": "",
        "historico_ia": criar_historico_ia(),   # transparência: acertos da IA revelados
        "ranking": carregar_ranking(CAMINHO_RANKING),
        "digitando_nome": False,                # True quando o jogador entra no ranking
        "nome": "",
        "pergunta": None,             # brincadeira do fim: "melhor", "certeza" ou "la_ele"
        "opcao_pergunta": 1,          # botão destacado na pergunta
        "sons_pendentes": [],         # sons pedidos pela partida, tocados no loop principal
        "ultimo_tiro_jogador": None,  # último tiro de cada lado (destaque e animação)
        "ultimo_tiro_cpu": None,
        "estatisticas": {
            "tiros": 0,
            "acertos": 0,
            "seguiu_ia": 0,       # tiros feitos na casa sugerida pela IA
            "ia_errou": 0,        # vezes em que seguiu a IA e era água
            "sonar_usado": 0,
        },
    }
    return estado


def iniciar_batalha(estado):
    """Sai da fase de posicionamento e começa a batalha (se a frota estiver completa)."""
    if not posicionamento_concluido(estado["posicionamento"]):
        estado["mensagem"] = "Ainda faltam navios para posicionar."
        return
    estado["vez"] = "jogador"
    estado["mensagem"] = "Sua vez! Clique no tabuleiro inimigo para atirar."
    nova_sugestao(estado)


def nova_sugestao(estado):
    """Pede ao Radar IA uma nova sugestão para o turno do jogador."""
    estado["sugestao"] = gerar_sugestao(estado["tab_cpu"], CHANCE_ACERTO_IA)


def encerrar_partida(estado, resultado):
    """Finaliza a partida e salva o recorde, se for o caso."""
    estado["vez"] = "fim"
    estado["resultado"] = resultado
    estado["sons_pendentes"].append(resultado)      # "vitoria" ou "derrota"
    estado["pergunta"] = "melhor"
    estado["opcao_pergunta"] = 1
    if estado["pontos"] > estado["recorde"]:
        estado["recorde"] = estado["pontos"]
        estado["novo_recorde"] = True
        salvar_recorde(CAMINHO_RECORDE, estado["recorde"])

    precisao = calcular_precisao(estado["estatisticas"]["acertos"], estado["estatisticas"]["tiros"])
    if entra_no_ranking(estado["ranking"], estado["pontos"], precisao, TAMANHO_RANKING):
        estado["digitando_nome"] = True
        estado["nome"] = ""


def salvar_nome_no_ranking(estado):
    """Insere o resultado da partida no ranking com o nome digitado e grava o arquivo."""
    stats = estado["estatisticas"]
    precisao = calcular_precisao(stats["acertos"], stats["tiros"])
    nome = limpar_nome(estado["nome"], TAMANHO_MAXIMO_NOME)
    estado["ranking"] = inserir_no_ranking(estado["ranking"], nome, estado["pontos"],
                                           precisao, TAMANHO_RANKING,
                                           NOMES_DIFICULDADE[estado["dificuldade"]])
    salvar_ranking(CAMINHO_RANKING, estado["ranking"])
    estado["digitando_nome"] = False


# ---------------------------------------------------------------------------
# Jogadas
# ---------------------------------------------------------------------------

def jogada_do_jogador(estado, casa, agora):
    """Executa o tiro do jogador na casa (linha, coluna) do tabuleiro da CPU."""
    sugestao = estado["sugestao"]
    seguiu_ia = sugestao is not None and casa == sugestao["casa"]
    ia_verificada = seguiu_ia and sugestao["verificada"]

    resultado, nome_navio = atirar(estado["tab_cpu"], casa[0], casa[1])
    if resultado in ("repetido", "invalido"):
        estado["mensagem"] = "Você já atirou nessa casa. Escolha outra."
        return

    estado["ultimo_tiro_jogador"] = registrar_tiro(casa, resultado, agora)
    estado["sons_pendentes"] += ["tiro", resultado]

    stats = estado["estatisticas"]
    stats["tiros"] += 1
    if seguiu_ia:
        stats["seguiu_ia"] += 1
        # Se o jogador ainda não tinha verificado, o tiro revela se a IA estava certa.
        if not ia_verificada:
            registrar_revelacao(estado["historico_ia"], resultado != "agua", sugestao["confianca"])

    ganho = pontos_do_tiro(resultado, seguiu_ia, ia_verificada,
                           PONTOS_ACERTO, PONTOS_AFUNDAR, PENALIDADE_IA_ERRADA)
    estado["pontos"] = calcular_pontos(estado["pontos"], ganho)

    texto_casa = nome_da_casa(casa[0], casa[1], LETRAS)
    if resultado == "agua":
        if seguiu_ia:
            stats["ia_errou"] += 1
        if ganho < 0:
            estado["mensagem"] = f"{texto_casa}: água! Você confiou na IA sem verificar ({ganho} pontos)."
        else:
            estado["mensagem"] = f"{texto_casa}: água."
    elif resultado == "acerto":
        stats["acertos"] += 1
        estado["mensagem"] = f"{texto_casa}: acertou um navio! (+{ganho})"
    else:
        stats["acertos"] += 1
        estado["mensagem"] = f"{texto_casa}: você afundou o {nome_navio}! (+{ganho})"

    # Afundar um navio devolve 1 uso de sonar (até o máximo da partida).
    sonar_antes = estado["verificacoes"]
    estado["verificacoes"] = sonar_apos_tiro(resultado, sonar_antes, VERIFICACOES_POR_PARTIDA)
    if estado["verificacoes"] > sonar_antes:
        estado["mensagem"] += " +1 sonar"

    if frota_destruida(estado["tab_cpu"]):
        encerrar_partida(estado, "vitoria")
        return

    # Passa a vez para a CPU, que vai "pensar" um pouco antes de atirar.
    estado["vez"] = "cpu"
    estado["momento_cpu"] = agora + ESPERA_CPU_MS
    estado["sugestao"] = None


def jogada_da_cpu(estado, agora=0):
    """Executa o tiro da CPU no tabuleiro do jogador."""
    casa = escolher_tiro(estado["tab_jogador"], estado["dificuldade"])
    if casa is None:
        return

    resultado, nome_navio = atirar(estado["tab_jogador"], casa[0], casa[1])
    estado["ultimo_tiro_cpu"] = registrar_tiro(casa, resultado, agora)
    estado["sons_pendentes"] += ["tiro", resultado]
    texto_casa = nome_da_casa(casa[0], casa[1], LETRAS)

    if resultado == "agua":
        estado["mensagem_cpu"] = f"CPU atirou em {texto_casa}: água."
    elif resultado == "acerto":
        estado["mensagem_cpu"] = f"CPU atirou em {texto_casa}: acertou seu {nome_navio}!"
    else:
        estado["mensagem_cpu"] = f"CPU atirou em {texto_casa}: afundou seu {nome_navio}!"

    if frota_destruida(estado["tab_jogador"]):
        encerrar_partida(estado, "derrota")
        return

    estado["vez"] = "jogador"
    nova_sugestao(estado)


def usar_sonar(estado):
    """Confere a sugestão atual da IA usando uma verificação do sonar."""
    resultado, restantes = verificar_sugestao(estado["sugestao"], estado["verificacoes"])
    estado["verificacoes"] = restantes

    if resultado == "sem_sonar":
        estado["mensagem"] = "Sem sonar! Agora você decide sozinho se confia na IA."
    elif resultado == "ja_verificada":
        estado["mensagem"] = "Essa sugestão já foi verificada."
    elif resultado in ("confirmada", "desmentida"):
        estado["estatisticas"]["sonar_usado"] += 1
        registrar_revelacao(estado["historico_ia"], resultado == "confirmada",
                            estado["sugestao"]["confianca"])
        casa = estado["sugestao"]["casa"]
        texto_casa = nome_da_casa(casa[0], casa[1], LETRAS)
        if resultado == "confirmada":
            estado["casas_confirmadas"].add(casa)
            estado["mensagem"] = f"Sonar: há um navio em {texto_casa}. A IA estava certa."
        else:
            estado["casas_desmentidas"].add(casa)
            estado["mensagem"] = f"Sonar: {texto_casa} é água. A IA errou, mesmo confiante!"


# ---------------------------------------------------------------------------
# Eventos e atualização
# ---------------------------------------------------------------------------

def processar_evento(estado, evento, agora):
    """Trata um evento da partida. Retorna False quando o jogador quer voltar ao menu (ESC)."""
    if evento.type == pygame.QUIT:
        return False

    # Na tela final, se o jogador entrou no ranking, as teclas digitam o nome.
    if estado["digitando_nome"]:
        return tratar_digitacao(estado, evento)

    # Fim de partida: a brincadeira "Você quer tentar dar seu melhor?"
    if estado["vez"] == "fim" and estado["pergunta"] is not None:
        resposta = tratar_pergunta(estado, evento)
        if resposta is not None:
            return resposta

    # Antes da batalha: o jogador posiciona a frota.
    if estado["vez"] == "posicionando":
        return tratar_posicionamento(estado, evento)

    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_ESCAPE:
            return False

        if estado["vez"] == "fim" and evento.key == pygame.K_r:
            reiniciar_partida(estado)
            return True

        if estado["vez"] == "jogador":
            if evento.key == pygame.K_SPACE and estado["sugestao"] is not None:
                jogada_do_jogador(estado, estado["sugestao"]["casa"], agora)
            elif evento.key == pygame.K_v:
                usar_sonar(estado)

    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        if estado["vez"] == "jogador":
            casa = pixel_para_casa(evento.pos[0], evento.pos[1], ORIGEM_CPU,
                                   TAMANHO_CASA, TAMANHO_TABULEIRO)
            if casa is not None:
                jogada_do_jogador(estado, casa, agora)

    return True


def reiniciar_partida(estado):
    """Começa uma nova partida mantendo a dificuldade."""
    dificuldade = estado["dificuldade"]
    estado.clear()
    estado.update(novo_estado(carregar_recorde(CAMINHO_RECORDE), dificuldade))


# Perguntas do fim de partida: textos e botões de cada etapa
PERGUNTAS = {
    "melhor": ("Você quer tentar dar seu melhor?", ["Não", "Sim"]),
    "certeza": ("Tem certeza que quer dar o seu melhor?",
                ["Sim (quero jogar)", "Sim (quero dar o meu melhor)"]),
}


def responder_pergunta(estado, indice):
    """Aplica a resposta escolhida. Retorna False para voltar ao menu, True caso contrário."""
    etapa = estado["pergunta"]
    if etapa == "melhor":
        if indice == 0:                      # Não -> volta ao menu
            return False
        estado["pergunta"] = "certeza"
        estado["opcao_pergunta"] = 0
    elif etapa == "certeza":
        if indice == 0:                      # Sim (quero jogar)
            reiniciar_partida(estado)
        else:                                # Sim (quero dar o meu melhor) -> LÁ ELEEEE!!!!
            estado["pergunta"] = "la_ele"
            estado["sons_pendentes"].append("la_ele")
    elif etapa == "la_ele":
        reiniciar_partida(estado)
    return True


def retangulos_da_pergunta(estado):
    """Retorna os pygame.Rect dos botões da pergunta atual (lado a lado, centralizados)."""
    if estado["pergunta"] not in PERGUNTAS:
        return []
    _, opcoes = PERGUNTAS[estado["pergunta"]]
    larguras = [150 if len(texto) < 6 else 20 + len(texto) * 10 for texto in opcoes]
    espaco = 30
    x = (LARGURA_TELA - sum(larguras) - espaco * (len(opcoes) - 1)) // 2
    retangulos = []
    for largura in larguras:
        retangulos.append(pygame.Rect(x, 488, largura, 40))
        x += largura + espaco
    return retangulos


def tratar_pergunta(estado, evento):
    """Trata teclas e cliques da pergunta do fim. Retorna True/False se tratou, None se não."""
    if estado["digitando_nome"]:
        return None

    if estado["pergunta"] == "la_ele":
        # Qualquer tecla (menos ESC) ou clique começa uma nova partida.
        if evento.type == pygame.MOUSEBUTTONDOWN or (
                evento.type == pygame.KEYDOWN and evento.key != pygame.K_ESCAPE):
            return responder_pergunta(estado, 0)
        return None

    total = len(PERGUNTAS[estado["pergunta"]][1])
    if evento.type == pygame.KEYDOWN:
        if evento.key in (pygame.K_LEFT, pygame.K_a, pygame.K_TAB):
            estado["opcao_pergunta"] = (estado["opcao_pergunta"] - 1) % total
            return True
        if evento.key in (pygame.K_RIGHT, pygame.K_d):
            estado["opcao_pergunta"] = (estado["opcao_pergunta"] + 1) % total
            return True
        if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return responder_pergunta(estado, estado["opcao_pergunta"])
    elif evento.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
        for i, ret in enumerate(retangulos_da_pergunta(estado)):
            if ret.collidepoint(evento.pos):
                estado["opcao_pergunta"] = i
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    return responder_pergunta(estado, i)
                return True
    return None


def tratar_posicionamento(estado, evento):
    """Trata os controles da fase de posicionamento. Retorna False se o jogador apertar ESC (menu)."""
    tabuleiro = estado["tab_jogador"]
    posicionamento = estado["posicionamento"]

    if evento.type == pygame.MOUSEBUTTONDOWN:
        if evento.button == 3:                       # clique direito gira o navio
            girar_navio(posicionamento)
        elif evento.button == 1:
            casa = pixel_para_casa(evento.pos[0], evento.pos[1], ORIGEM_JOGADOR,
                                   TAMANHO_CASA, TAMANHO_TABULEIRO)
            if casa is not None and not posicionamento_concluido(posicionamento):
                nome, _ = navio_atual(posicionamento)
                if confirmar_posicionamento(tabuleiro, posicionamento, casa[0], casa[1]):
                    estado["mensagem"] = f"{nome} posicionado."
                else:
                    estado["mensagem"] = "Posição inválida: o navio sai do tabuleiro ou fica em cima de outro."

    elif evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_ESCAPE:
            return False
        if evento.key == pygame.K_r:
            girar_navio(posicionamento)
        elif evento.key == pygame.K_a:
            completar_aleatorio(tabuleiro, posicionamento)
            estado["mensagem"] = "Navios restantes posicionados automaticamente."
        elif evento.key == pygame.K_BACKSPACE:
            if desfazer_posicionamento(tabuleiro, posicionamento):
                estado["mensagem"] = "Último navio removido."
        elif evento.key == pygame.K_d:
            if estado["dificuldade"] == FACIL:
                estado["dificuldade"] = MEDIO
            else:
                estado["dificuldade"] = FACIL
            estado["mensagem"] = f"Dificuldade da CPU: {NOMES_DIFICULDADE[estado['dificuldade']]}."
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            iniciar_batalha(estado)

    if posicionamento_concluido(posicionamento) and estado["vez"] == "posicionando":
        estado["mensagem"] = "Frota pronta! Aperte ENTER para começar (BACKSPACE desfaz)."
    return True


def tratar_digitacao(estado, evento):
    """Trata a digitação do nome para o ranking. Retorna False se o jogador apertar ESC (menu)."""
    if evento.type == pygame.TEXTINPUT:
        # Ignora espaços no começo (ex.: o ESPAÇO do último tiro também gera texto).
        if estado["nome"] == "" and evento.text.isspace():
            return True
        if len(estado["nome"]) < TAMANHO_MAXIMO_NOME:
            estado["nome"] += evento.text
            estado["nome"] = estado["nome"][:TAMANHO_MAXIMO_NOME]
    elif evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_ESCAPE:
            return False
        if evento.key == pygame.K_BACKSPACE:
            estado["nome"] = estado["nome"][:-1]
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            salvar_nome_no_ranking(estado)
    return True


def atualizar(estado, agora):
    """Atualiza o que depende do tempo: a CPU atira depois da espera."""
    if estado["vez"] == "cpu" and agora >= estado["momento_cpu"]:
        jogada_da_cpu(estado, agora)


# ---------------------------------------------------------------------------
# Desenho
# ---------------------------------------------------------------------------

def carregar_fontes():
    """Cria as fontes usadas no jogo (fonte padrão do Pygame, sem arquivos externos)."""
    return {
        "titulo": pygame.font.Font(None, 40),
        "normal": pygame.font.Font(None, 24),
        "pequena": pygame.font.Font(None, 20),
        "grande": pygame.font.Font(None, 72),
        "gigante": pygame.font.Font(None, 200),
    }


def escrever(tela, fonte, texto, cor, x, y, centralizado=False):
    """Desenha um texto na tela."""
    imagem = fonte.render(texto, True, cor)
    retangulo = imagem.get_rect()
    if centralizado:
        retangulo.midtop = (x, y)
    else:
        retangulo.topleft = (x, y)
    tela.blit(imagem, retangulo)


def retangulo_da_casa(origem, linha, coluna):
    """Retorna o pygame.Rect de uma casa do tabuleiro."""
    x = origem[0] + coluna * TAMANHO_CASA
    y = origem[1] + linha * TAMANHO_CASA
    return pygame.Rect(x, y, TAMANHO_CASA, TAMANHO_CASA)


def desenhar_coordenadas(tela, fontes, origem):
    """Desenha os números das colunas e as letras das linhas ao redor do tabuleiro."""
    for i in range(TAMANHO_TABULEIRO):
        x_centro = origem[0] + i * TAMANHO_CASA + TAMANHO_CASA // 2
        escrever(tela, fontes["pequena"], str(i + 1), CINZA, x_centro, origem[1] - 18, True)
        y = origem[1] + i * TAMANHO_CASA + 9
        escrever(tela, fontes["pequena"], LETRAS[i], CINZA, origem[0] - 18, y)


def desenhar_tabuleiro(tela, fontes, tabuleiro, origem, mostrar_navios, estado=None):
    """Desenha um tabuleiro. Os navios só aparecem se mostrar_navios for True.

    Quando estado é informado (tabuleiro da CPU), desenha também a sugestão da
    IA, as marcas do sonar e o destaque da casa sob o mouse.
    """
    desenhar_coordenadas(tela, fontes, origem)
    posicao_mouse = pygame.mouse.get_pos()

    for linha in range(TAMANHO_TABULEIRO):
        for coluna in range(TAMANHO_TABULEIRO):
            ret = retangulo_da_casa(origem, linha, coluna)
            casa = (linha, coluna)
            navio_aqui = tem_navio(tabuleiro, linha, coluna)

            cor = AZUL_MAR
            if mostrar_navios and navio_aqui:
                cor = CINZA_NAVIO
            if casa in tabuleiro["tiros"] and navio_aqui:
                cor = VERMELHO_ESCURO if casa_de_navio_afundado(tabuleiro, linha, coluna) else VERMELHO
            pygame.draw.rect(tela, cor, ret)
            pygame.draw.rect(tela, AZUL_LINHA, ret, 1)

            if casa in tabuleiro["tiros"]:
                if navio_aqui:
                    # "X" sobre o acerto
                    pygame.draw.line(tela, BRANCO, ret.inflate(-12, -12).topleft, ret.inflate(-12, -12).bottomright, 2)
                    pygame.draw.line(tela, BRANCO, ret.inflate(-12, -12).topright, ret.inflate(-12, -12).bottomleft, 2)
                else:
                    # bolinha branca = tiro na água
                    pygame.draw.circle(tela, BRANCO, ret.center, 4)

            if estado is None:
                continue

            # Marcas do sonar (só no tabuleiro inimigo)
            if casa in estado["casas_desmentidas"] and casa not in tabuleiro["tiros"]:
                pygame.draw.circle(tela, CINZA, ret.center, 6, 1)
            if casa in estado["casas_confirmadas"] and casa not in tabuleiro["tiros"]:
                pygame.draw.rect(tela, LARANJA, ret.inflate(-4, -4), 3)

            # Destaque da casa sob o mouse na vez do jogador
            if estado["vez"] == "jogador" and ret.collidepoint(posicao_mouse):
                pygame.draw.rect(tela, BRANCO, ret, 2)

    # Sugestão do Radar IA
    if estado is not None and estado["sugestao"] is not None and estado["vez"] == "jogador":
        casa = estado["sugestao"]["casa"]
        ret = retangulo_da_casa(origem, casa[0], casa[1])
        pygame.draw.rect(tela, AMARELO, ret, 3)
        escrever(tela, fontes["normal"], "?", AMARELO, ret.centerx, ret.y + 8, True)


def desenhar_painel(tela, fontes, estado):
    """Desenha as informações da partida abaixo dos tabuleiros."""
    stats = estado["estatisticas"]
    y = 448

    # Coluna da esquerda: Radar IA e mensagens
    sugestao = estado["sugestao"]
    if estado["vez"] == "jogador" and sugestao is not None:
        casa = nome_da_casa(sugestao["casa"][0], sugestao["casa"][1], LETRAS)
        escrever(tela, fontes["normal"],
                 f"Radar IA sugere {casa} com {sugestao['confianca']}% de confiança",
                 AMARELO, 40, y)
        # Transparência: a IA explica o motivo da sugestão
        escrever(tela, fontes["pequena"], f"Motivo: {sugestao['motivo']}", CINZA, 40, y + 24)
        if sugestao["verificada"]:
            texto, cor = ("Sonar: CONFIRMADA", VERDE) if sugestao["correta"] else ("Sonar: DESMENTIDA", VERMELHO)
        else:
            texto, cor = "Não verificada", CINZA
        escrever(tela, fontes["pequena"], texto, cor, 300, y + 24)
    elif estado["vez"] == "cpu":
        escrever(tela, fontes["normal"], "Vez da CPU...", CINZA, 40, y)
    escrever(tela, fontes["normal"], estado["mensagem"], BRANCO, 40, y + 50)
    escrever(tela, fontes["normal"], estado["mensagem_cpu"], CINZA, 40, y + 76)

    # Coluna da direita: desempenho
    precisao = calcular_precisao(stats["acertos"], stats["tiros"])
    x = 560
    escrever(tela, fontes["normal"], f"Pontos: {estado['pontos']}   Recorde: {estado['recorde']}", BRANCO, x, y)
    escrever(tela, fontes["pequena"], f"Tiros: {stats['tiros']}  Acertos: {stats['acertos']}  ({precisao}%)", CINZA, x, y + 24)

    # Transparência: desempenho real da IA nas sugestões já reveladas
    historico = estado["historico_ia"]
    taxa = taxa_acerto_ia(historico)
    if taxa is None:
        texto_ia = "Histórico da IA: sem dados ainda"
    else:
        texto_ia = f"Histórico da IA: {historico['corretas']}/{historico['reveladas']} certas ({taxa}%)"
    escrever(tela, fontes["pequena"], texto_ia, AMARELO, x, y + 76)
    escrever(tela, fontes["pequena"],
             f"CPU: {NOMES_DIFICULDADE[estado['dificuldade']]}     Sonar restante: {estado['verificacoes']}",
             LARANJA, x, y + 50)

    # Controles
    escrever(tela, fontes["pequena"],
             "Clique: atirar   |   ESPAÇO: seguir a IA   |   V: verificar com sonar   |   ESC: menu",
             CINZA, LARGURA_TELA // 2, ALTURA_TELA - 26, True)


def desenhar_previa(tela, estado):
    """Desenha a "sombra" do navio da vez sob o mouse: verde se cabe, vermelha se não cabe."""
    x, y = pygame.mouse.get_pos()
    casa = pixel_para_casa(x, y, ORIGEM_JOGADOR, TAMANHO_CASA, TAMANHO_TABULEIRO)
    if casa is None:
        return

    casas, valido = previa_posicionamento(estado["tab_jogador"], estado["posicionamento"],
                                          casa[0], casa[1])
    cor = VERDE_PREVIA if valido else VERMELHO_PREVIA
    for linha, coluna in casas:
        ret = retangulo_da_casa(ORIGEM_JOGADOR, linha, coluna)
        pygame.draw.rect(tela, cor, ret)
        pygame.draw.rect(tela, BRANCO, ret, 1)


def desenhar_painel_posicionamento(tela, fontes, estado):
    """Desenha as instruções da fase de posicionamento abaixo dos tabuleiros."""
    posicionamento = estado["posicionamento"]
    y = 448

    atual = navio_atual(posicionamento)
    if atual is None:
        escrever(tela, fontes["normal"], "Frota completa!", VERDE, 40, y)
    else:
        nome, tamanho = atual
        sentido = "horizontal" if posicionamento["horizontal"] else "vertical"
        escrever(tela, fontes["normal"], f"Posicione o {nome} ({tamanho} casas) - {sentido}",
                 AMARELO, 40, y)

    escrever(tela, fontes["pequena"],
             f"Dificuldade da CPU: {NOMES_DIFICULDADE[estado['dificuldade']]}  (D para trocar)",
             LARANJA, 40, y + 24)
    escrever(tela, fontes["normal"], estado["mensagem"], BRANCO, 40, y + 50)

    colocados = posicionamento["indice"]
    escrever(tela, fontes["normal"], f"Navios: {colocados} de {len(posicionamento['frota'])}",
             BRANCO, 560, y)

    escrever(tela, fontes["pequena"],
             "Clique: colocar navio   |   R ou clique direito: girar   |   A: automático",
             CINZA, LARGURA_TELA // 2, ALTURA_TELA - 46, True)
    escrever(tela, fontes["pequena"],
             "BACKSPACE: desfazer   |   D: dificuldade   |   ENTER: começar   |   ESC: menu",
             CINZA, LARGURA_TELA // 2, ALTURA_TELA - 26, True)


def desenhar_fim(tela, fontes, estado):
    """Desenha a tela de fim de partida: resumo, reflexão sobre a IA e ranking."""
    cobertura = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    cobertura.fill((0, 0, 0, 200))
    tela.blit(cobertura, (0, 0))

    stats = estado["estatisticas"]
    centro = LARGURA_TELA // 2

    if estado["resultado"] == "vitoria":
        escrever(tela, fontes["grande"], "VITÓRIA!", VERDE, centro, 40, True)
    else:
        escrever(tela, fontes["grande"], "DERROTA", VERMELHO, centro, 40, True)

    precisao = calcular_precisao(stats["acertos"], stats["tiros"])
    taxa = taxa_acerto_ia(estado["historico_ia"])
    texto_taxa = "sem dados" if taxa is None else f"{taxa}%"
    linhas = [
        f"Pontos: {estado['pontos']}" + ("   (novo recorde!)" if estado["novo_recorde"] else ""),
        f"Tiros: {stats['tiros']}   Acertos: {stats['acertos']}   Precisão: {precisao}%",
        f"Você seguiu a IA {stats['seguiu_ia']} vezes e ela errou {stats['ia_errou']} delas.",
        f"Acerto real da IA nas sugestões reveladas: {texto_taxa}   |   Sonar usado: {stats['sonar_usado']}",
    ]
    y = 104
    for linha in linhas:
        escrever(tela, fontes["normal"], linha, BRANCO, centro, y, True)
        y += 26

    # Relatório de confiabilidade: o que a IA prometeu x o que ela entregou
    partes = []
    for faixa, reveladas, corretas, taxa in relatorio_por_faixa(estado["historico_ia"]):
        if taxa is None:
            partes.append(f"{faixa}: -")
        else:
            partes.append(f"{faixa}: {corretas}/{reveladas} ({taxa}%)")
    escrever(tela, fontes["pequena"], "Acerto real da IA por confiança anunciada:", LARANJA, centro, y + 2, True)
    escrever(tela, fontes["pequena"], "     ".join(partes), BRANCO, centro, y + 20, True)

    escrever(tela, fontes["normal"],
             "Lembre-se: confiança alta não garante resposta certa. Verifique!",
             AMARELO, centro, y + 44, True)

    y = 280
    if estado["digitando_nome"]:
        escrever(tela, fontes["titulo"], "Você entrou no ranking!", VERDE, centro, y, True)
        escrever(tela, fontes["normal"], "Digite seu nome e aperte ENTER:", BRANCO, centro, y + 50, True)
        caixa = pygame.Rect(0, 0, 300, 40)
        caixa.midtop = (centro, y + 80)
        pygame.draw.rect(tela, AZUL_MAR, caixa)
        pygame.draw.rect(tela, BRANCO, caixa, 2)
        escrever(tela, fontes["titulo"], estado["nome"] + "_", BRANCO, centro, y + 86, True)
        escrever(tela, fontes["pequena"], "ESC: voltar ao menu sem salvar", CINZA, centro, ALTURA_TELA - 40, True)
        return

    escrever(tela, fontes["normal"], f"RANKING (top {TAMANHO_RANKING})", LARANJA, centro, y, True)
    if not estado["ranking"]:
        escrever(tela, fontes["normal"], "Ainda não há resultados.", CINZA, centro, y + 30, True)
    for posicao, item in enumerate(estado["ranking"], start=1):
        texto = f"{posicao}º  {item['nome']}  -  {item['pontos']} pts  -  {item['precisao']}%"
        if item["dificuldade"] != "-":
            texto += f"  -  {item['dificuldade']}"
        escrever(tela, fontes["normal"], texto, BRANCO, centro, y + 6 + posicao * 28, True)

    desenhar_pergunta(tela, fontes, estado)
    if estado["pergunta"] != "la_ele":
        escrever(tela, fontes["pequena"], "R: jogar de novo    ESC: menu", CINZA, centro, ALTURA_TELA - 44, True)


def desenhar_pergunta(tela, fontes, estado):
    """Desenha a pergunta do fim de partida (ou o LÁ ELEEEE!!!! em tela cheia)."""
    if estado["pergunta"] == "la_ele":
        desenhar_la_ele(tela, fontes)
        return
    if estado["pergunta"] not in PERGUNTAS:
        return

    texto, opcoes = PERGUNTAS[estado["pergunta"]]
    escrever(tela, fontes["normal"], texto, AMARELO, LARGURA_TELA // 2, 458, True)
    for i, ret in enumerate(retangulos_da_pergunta(estado)):
        destacada = i == estado["opcao_pergunta"]
        pygame.draw.rect(tela, AZUL_MAR if destacada else AZUL_FUNDO, ret, border_radius=8)
        pygame.draw.rect(tela, AMARELO if destacada else AZUL_LINHA, ret, 2, border_radius=8)
        escrever(tela, fontes["normal"], opcoes[i], AMARELO if destacada else BRANCO,
                 ret.centerx, ret.y + 12, True)


def desenhar_la_ele(tela, fontes):
    """Tela cheia piscando com "LÁ ELEEEE!!!!" (o áudio toca junto)."""
    agora = pygame.time.get_ticks()
    fundo = VERMELHO if (agora // 150) % 2 == 0 else AZUL_FUNDO
    tela.fill(fundo)
    cor = AMARELO if (agora // 150) % 2 == 0 else BRANCO
    imagem = fontes["gigante"].render("LÁ ELEEEE!!!!", True, cor)
    # Aumenta e diminui um pouco, sempre cabendo na largura da tela
    escala = (LARGURA_TELA - 40) / imagem.get_width() * (0.92 + 0.08 * ((agora // 100) % 2))
    imagem = pygame.transform.smoothscale(
        imagem, (int(imagem.get_width() * escala), int(imagem.get_height() * escala)))
    tremor = 6 if (agora // 60) % 2 == 0 else -6
    ret = imagem.get_rect(center=(LARGURA_TELA // 2 + tremor, ALTURA_TELA // 2 - 20))
    tela.blit(imagem, ret)
    escrever(tela, fontes["normal"], "Qualquer tecla: jogar de novo    ESC: menu", BRANCO,
             LARGURA_TELA // 2, ALTURA_TELA - 60, True)


def desenhar_efeitos(tela, estado, agora=None):
    """Desenha o contorno dos navios inimigos afundados, o último tiro de cada lado
    e a animação curta dos tiros recentes."""
    if agora is None:
        agora = pygame.time.get_ticks()
    tiro_jogador = estado["ultimo_tiro_jogador"]
    tiro_cpu = estado["ultimo_tiro_cpu"]
    desenhar_contorno_afundados(tela, estado["tab_cpu"], ORIGEM_CPU)
    desenhar_animacao(tela, tiro_jogador, ORIGEM_CPU, agora, estado["tab_cpu"])
    desenhar_animacao(tela, tiro_cpu, ORIGEM_JOGADOR, agora, estado["tab_jogador"])
    desenhar_ultimo_tiro(tela, tiro_jogador, ORIGEM_CPU, agora)
    desenhar_ultimo_tiro(tela, tiro_cpu, ORIGEM_JOGADOR, agora)
    aplicar_tremor(tela, (tiro_jogador, tiro_cpu), agora)


def desenhar(tela, fontes, estado):
    """Desenha a cena completa."""
    tela.fill(AZUL_FUNDO)
    escrever(tela, fontes["titulo"], "BATALHA NAVAL: RADAR IA", BRANCO, LARGURA_TELA // 2, 14, True)

    escrever(tela, fontes["normal"],
             f"Sua frota  (navios: {navios_restantes(estado['tab_jogador'])})",
             BRANCO, ORIGEM_JOGADOR[0], 58)
    escrever(tela, fontes["normal"],
             f"Frota inimiga  (navios: {navios_restantes(estado['tab_cpu'])})",
             BRANCO, ORIGEM_CPU[0], 58)

    desenhar_tabuleiro(tela, fontes, estado["tab_jogador"], ORIGEM_JOGADOR, True)
    desenhar_tabuleiro(tela, fontes, estado["tab_cpu"], ORIGEM_CPU, False, estado)

    if estado["vez"] == "posicionando":
        desenhar_previa(tela, estado)
        desenhar_painel_posicionamento(tela, fontes, estado)
        return

    desenhar_efeitos(tela, estado)
    desenhar_painel(tela, fontes, estado)

    if estado["vez"] == "fim":
        desenhar_fim(tela, fontes, estado)


# ---------------------------------------------------------------------------
# Loop principal
# ---------------------------------------------------------------------------

def executar_jogo():
    """Executa o loop principal: alterna entre o menu e a partida."""
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)
    relogio = pygame.time.Clock()
    fontes = carregar_fontes()
    sons = carregar_sons()      # dicionário vazio se o som falhar: o jogo segue em silêncio
    audio = criar_audio()       # som ligado/desligado (tecla M), vale no menu e na partida

    menu = criar_menu()
    estado = None
    modo = "menu"          # "menu" ou "partida"
    rodando = True

    # Loop principal: processa entrada, atualiza estado e desenha a cena.
    while rodando:
        relogio.tick(FPS)
        agora = pygame.time.get_ticks()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif eh_tecla_de_som(evento) and not (modo == "partida" and estado["digitando_nome"]):
                # M liga/desliga o som (menos quando o jogador está digitando o nome)
                alternar_som(audio)
            elif modo == "menu":
                acao = processar_evento_menu(menu, evento)
                if acao == "sair":
                    rodando = False
                elif acao == "jogar":
                    estado = novo_estado(carregar_recorde(CAMINHO_RECORDE), menu["dificuldade"])
                    modo = "partida"
            elif not processar_evento(estado, evento, agora):
                # ESC durante a partida: volta ao menu, mantendo a dificuldade escolhida.
                menu["dificuldade"] = estado["dificuldade"]
                menu["tela"] = "menu"
                atualizar_dados(menu)
                modo = "menu"

        if modo == "partida":
            atualizar(estado, agora)
            descartar_se_mudo(audio, estado["sons_pendentes"])
            tocar_pendentes(sons, estado["sons_pendentes"])
            # Informações também na barra de título da janela
            pygame.display.set_caption(
                f"{TITULO_JOGO} | Pontos: {estado['pontos']} | Recorde: {estado['recorde']}"
            )
            desenhar(tela, fontes, estado)
        else:
            pygame.display.set_caption(TITULO_JOGO)
            desenhar_menu(tela, fontes, menu)

        desenhar_indicador_som(tela, fontes["pequena"], audio)
        pygame.display.flip()

    pygame.quit()
