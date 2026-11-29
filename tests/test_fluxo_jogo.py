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
