"""Testes do fluxo da partida em src/jogo.py, simulando eventos do Pygame (sem abrir janela)."""

import pygame

from src import jogo
from src.config import ORIGEM_JOGADOR, ORIGEM_CPU, TAMANHO_CASA
from src.cpu import FACIL, MEDIO


def clique(origem, linha, coluna, botao=1):
    """Cria um evento de clique no centro de uma casa do tabuleiro."""
    x = origem[0] + coluna * TAMANHO_CASA + TAMANHO_CASA // 2
    y = origem[1] + linha * TAMANHO_CASA + TAMANHO_CASA // 2
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=botao, pos=(x, y))


def tecla(codigo):
    """Cria um evento de tecla pressionada."""
    return pygame.event.Event(pygame.KEYDOWN, key=codigo)


def test_partida_comeca_no_posicionamento():
    """A partida abre na fase de posicionamento, sem navios do jogador."""
    estado = jogo.novo_estado(0)
    assert estado["vez"] == "posicionando"
    assert estado["tab_jogador"]["navios"] == []
    assert len(estado["tab_cpu"]["navios"]) == 5


def test_nao_comeca_sem_a_frota_completa():
    """ENTER com navios faltando nao inicia a batalha."""
    estado = jogo.novo_estado(0)
    jogo.processar_evento(estado, clique(ORIGEM_JOGADOR, 0, 0), 0)
    jogo.processar_evento(estado, tecla(pygame.K_RETURN), 0)
    assert estado["vez"] == "posicionando"
    assert len(estado["tab_jogador"]["navios"]) == 1


def test_posicionar_trocar_dificuldade_e_comecar():
    """Clique coloca navio, A completa, D troca a dificuldade e ENTER comeca."""
    estado = jogo.novo_estado(0)
    jogo.processar_evento(estado, tecla(pygame.K_r), 0)             # gira para vertical
    jogo.processar_evento(estado, clique(ORIGEM_JOGADOR, 0, 0), 0)  # porta-avioes vertical
    assert estado["tab_jogador"]["navios"][0]["casas"][1] == (1, 0)

    jogo.processar_evento(estado, tecla(pygame.K_a), 0)
    assert len(estado["tab_jogador"]["navios"]) == 5

    assert estado["dificuldade"] == FACIL
    jogo.processar_evento(estado, tecla(pygame.K_d), 0)
    assert estado["dificuldade"] == MEDIO

    jogo.processar_evento(estado, tecla(pygame.K_RETURN), 0)
    assert estado["vez"] == "jogador"
    assert estado["sugestao"] is not None


def test_clique_no_inimigo_so_vale_na_batalha():
    """Durante o posicionamento, clicar no tabuleiro inimigo nao atira."""
    estado = jogo.novo_estado(0)
    jogo.processar_evento(estado, clique(ORIGEM_CPU, 3, 3), 0)
    assert estado["tab_cpu"]["tiros"] == set()


def comecar_batalha():
    """Cria uma partida com a frota posicionada automaticamente, já na vez do jogador."""
    estado = jogo.novo_estado(0)
    jogo.processar_evento(estado, tecla(pygame.K_a), 0)
    jogo.processar_evento(estado, tecla(pygame.K_RETURN), 0)
    return estado


def test_tiro_do_jogador_pede_sons_e_marca_ultimo_tiro():
    """O tiro pede o som do tiro e o do resultado, e vira o último tiro do jogador."""
    estado = comecar_batalha()
    jogo.processar_evento(estado, clique(ORIGEM_CPU, 4, 6), 1000)

    ultimo = estado["ultimo_tiro_jogador"]
    assert ultimo["casa"] == (4, 6)
    assert ultimo["momento"] == 1000
    assert estado["sons_pendentes"] == ["tiro", ultimo["resultado"]]
    assert ultimo["resultado"] in ("agua", "acerto", "afundou")


def test_tiro_repetido_nao_toca_som_nem_muda_ultimo_tiro():
    estado = comecar_batalha()
    jogo.processar_evento(estado, clique(ORIGEM_CPU, 0, 0), 1000)
    estado["sons_pendentes"].clear()
    estado["vez"] = "jogador"
    jogo.processar_evento(estado, clique(ORIGEM_CPU, 0, 0), 2000)
    assert estado["sons_pendentes"] == []
    assert estado["ultimo_tiro_jogador"]["momento"] == 1000


def test_tiro_da_cpu_marca_ultimo_tiro_da_cpu():
    """Depois da espera, a CPU atira, toca os sons e marca o último tiro dela."""
    estado = comecar_batalha()
    jogo.processar_evento(estado, clique(ORIGEM_CPU, 4, 6), 1000)
    estado["sons_pendentes"].clear()
    jogo.atualizar(estado, 5000)

    ultimo = estado["ultimo_tiro_cpu"]
    assert ultimo is not None and ultimo["momento"] == 5000
    assert ultimo["casa"] in estado["tab_jogador"]["tiros"]
    assert estado["sons_pendentes"][:2] == ["tiro", ultimo["resultado"]]


def test_fim_de_partida_pede_som_de_vitoria(monkeypatch):
    """Afundar o último navio da CPU pede o som de vitória."""
    monkeypatch.setattr(jogo, "salvar_recorde", lambda caminho, pontos: None)
    estado = comecar_batalha()
    casas = [casa for navio in estado["tab_cpu"]["navios"] for casa in navio["casas"]]
    for casa in casas:
        estado["vez"] = "jogador"
        jogo.jogada_do_jogador(estado, casa, 0)
    assert estado["resultado"] == "vitoria"
    assert estado["sons_pendentes"][-1] == "vitoria"


# ---------------------------------------------------------------------------
# Brincadeira do fim de partida: "Você quer tentar dar seu melhor?"
# ---------------------------------------------------------------------------

def partida_encerrada():
    """Cria uma partida e encerra como vitoria, sem entrar no ranking."""
    estado = jogo.novo_estado(0)
    jogo.processar_evento(estado, tecla(pygame.K_a), 0)
    jogo.processar_evento(estado, tecla(pygame.K_RETURN), 0)
    jogo.encerrar_partida(estado, "vitoria")
    estado["digitando_nome"] = False
    return estado


def test_fim_pergunta_se_quer_dar_o_melhor():
    """Ao acabar a partida aparece a primeira pergunta."""
    estado = partida_encerrada()
    assert estado["pergunta"] == "melhor"


def test_responder_nao_volta_ao_menu():
    """'Nao' na primeira pergunta pede volta ao menu (retorna False)."""
    estado = partida_encerrada()
    assert jogo.responder_pergunta(estado, 0) is False


def test_sim_e_depois_quero_jogar_reinicia():
    """'Sim' leva a segunda pergunta; 'Sim (quero jogar)' comeca nova partida."""
    estado = partida_encerrada()
    jogo.responder_pergunta(estado, 1)
    assert estado["pergunta"] == "certeza"
    jogo.responder_pergunta(estado, 0)
    assert estado["vez"] == "posicionando"
    assert estado["pergunta"] is None


def test_dar_o_melhor_mostra_la_ele_com_audio():
    """'Sim (quero dar o meu melhor)' mostra o LA ELE e pede o audio."""
    estado = partida_encerrada()
    jogo.responder_pergunta(estado, 1)
    jogo.responder_pergunta(estado, 1)
    assert estado["pergunta"] == "la_ele"
    assert "la_ele" in estado["sons_pendentes"]
    jogo.processar_evento(estado, tecla(pygame.K_SPACE), 0)   # qualquer tecla: nova partida
    assert estado["vez"] == "posicionando"


def test_pergunta_pelo_teclado():
    """Setas trocam o botao destacado e ENTER confirma."""
    estado = partida_encerrada()
    jogo.processar_evento(estado, tecla(pygame.K_LEFT), 0)
    assert estado["opcao_pergunta"] == 0
    assert jogo.processar_evento(estado, tecla(pygame.K_RETURN), 0) is False
