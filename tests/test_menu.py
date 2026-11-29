"""Testes do menu inicial em src/menu.py, simulando eventos do Pygame (sem abrir janela)."""

import pygame

from src import jogo
from src.cpu import FACIL, MEDIO
from src.menu import (
    OPCOES,
    criar_menu,
    mover_selecao,
    alternar_dificuldade,
    texto_da_opcao,
    retangulos_das_opcoes,
    processar_evento_menu,
)


def tecla(codigo):
    """Cria um evento de tecla pressionada."""
    return pygame.event.Event(pygame.KEYDOWN, key=codigo)


def clique_na_opcao(nome):
    """Cria um evento de clique no centro do botão da opção informada."""
    ret = retangulos_das_opcoes()[OPCOES.index(nome)]
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=ret.center)


def test_mover_selecao_da_a_volta():
    """Subir na primeira opcao vai para a ultima, e descer na ultima volta para a primeira."""
    assert mover_selecao(0, -1, 5) == 4
    assert mover_selecao(4, 1, 5) == 0
    assert mover_selecao(2, 1, 5) == 3


def test_alternar_dificuldade():
    """Facil vira Medio e Medio vira Facil."""
    assert alternar_dificuldade(FACIL) == MEDIO
    assert alternar_dificuldade(MEDIO) == FACIL


def test_menu_comeca_em_jogar_no_facil():
    """O menu abre na tela principal, com 'Jogar' destacado e dificuldade Facil."""
    menu = criar_menu()
    assert menu["tela"] == "menu"
    assert OPCOES[menu["selecionada"]] == "jogar"
    assert texto_da_opcao(menu, "dificuldade") == "Dificuldade: Fácil"


def test_enter_em_jogar_inicia_a_partida():
    """ENTER com 'Jogar' destacado retorna a acao 'jogar'."""
    menu = criar_menu()
    assert processar_evento_menu(menu, tecla(pygame.K_RETURN)) == "jogar"


def test_trocar_dificuldade_pelo_menu():
    """Clicar em 'Dificuldade' alterna entre Facil e Medio."""
    menu = criar_menu()
    assert processar_evento_menu(menu, clique_na_opcao("dificuldade")) is None
    assert menu["dificuldade"] == MEDIO
    processar_evento_menu(menu, clique_na_opcao("dificuldade"))
    assert menu["dificuldade"] == FACIL


def test_abrir_e_fechar_como_jogar():
    """'Como jogar' abre a tela de regras; ESC volta ao menu."""
    menu = criar_menu()
    processar_evento_menu(menu, clique_na_opcao("como_jogar"))
    assert menu["tela"] == "como_jogar"
    processar_evento_menu(menu, tecla(pygame.K_ESCAPE))
    assert menu["tela"] == "menu"


def test_abrir_ranking_com_as_setas():
    """Descer duas vezes e apertar ENTER abre o ranking."""
    menu = criar_menu()
    processar_evento_menu(menu, tecla(pygame.K_DOWN))
    processar_evento_menu(menu, tecla(pygame.K_DOWN))
    assert OPCOES[menu["selecionada"]] == "ranking"
    processar_evento_menu(menu, tecla(pygame.K_RETURN))
    assert menu["tela"] == "ranking"


def test_sair_pelo_menu():
    """A opcao 'Sair' e o ESC no menu principal retornam 'sair'."""
    menu = criar_menu()
    assert processar_evento_menu(menu, clique_na_opcao("sair")) == "sair"
    assert processar_evento_menu(criar_menu(), tecla(pygame.K_ESCAPE)) == "sair"


def test_esc_na_partida_pede_volta_ao_menu():
    """Na partida, ESC faz processar_evento retornar False (voltar ao menu)."""
    estado = jogo.novo_estado(0)
    assert jogo.processar_evento(estado, tecla(pygame.K_a), 0) is True
    assert jogo.processar_evento(estado, tecla(pygame.K_ESCAPE), 0) is False
