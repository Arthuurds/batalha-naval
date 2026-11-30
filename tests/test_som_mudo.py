"""Testes da tecla M (ligar/desligar o som), em src/efeitos.py.

Rodar na raiz do projeto: python -m pytest
"""

import pygame

from src import efeitos as ef


class Evento:
    """Imita um evento do Pygame (só o que as funções usam)."""

    def __init__(self, tipo, tecla=None):
        self.type = tipo
        self.key = tecla


def test_criar_audio_comeca_ligado():
    assert ef.criar_audio() == {"ligado": True}
    assert ef.criar_audio(False) == {"ligado": False}


def test_eh_tecla_de_som():
    assert ef.eh_tecla_de_som(Evento(pygame.KEYDOWN, pygame.K_m))
    assert not ef.eh_tecla_de_som(Evento(pygame.KEYDOWN, pygame.K_v))
    assert not ef.eh_tecla_de_som(Evento(pygame.KEYUP, pygame.K_m))       # soltar não conta
    assert not ef.eh_tecla_de_som(Evento(pygame.MOUSEBUTTONDOWN))


def test_alternar_som_liga_e_desliga():
    audio = ef.criar_audio()
    assert ef.alternar_som(audio) is False
    assert audio["ligado"] is False
    assert ef.alternar_som(audio) is True
    assert audio["ligado"] is True


def test_parar_sons_sem_mixer_nao_da_erro():
    ef.parar_sons()     # mixer não iniciado nos testes: não pode quebrar


def test_mudo_descarta_os_sons_pendentes():
    audio = ef.criar_audio(ligado=False)
    pendentes = ["tiro", "acerto"]
    ef.descartar_se_mudo(audio, pendentes)
    assert pendentes == []


def test_ligado_mantem_os_sons_pendentes():
    audio = ef.criar_audio(ligado=True)
    pendentes = ["tiro", "agua"]
    ef.descartar_se_mudo(audio, pendentes)
    assert pendentes == ["tiro", "agua"]


def test_descartar_esvazia_a_mesma_lista_da_partida():
    # A lista tem que ser esvaziada no lugar, e não trocada por outra,
    # porque o jogo.py usa a mesma lista guardada em estado["sons_pendentes"].
    estado = {"sons_pendentes": ["vitoria"]}
    lista_original = estado["sons_pendentes"]
    ef.descartar_se_mudo(ef.criar_audio(False), estado["sons_pendentes"])
    assert lista_original == []
    assert estado["sons_pendentes"] is lista_original


def test_texto_do_som():
    assert ef.texto_do_som({"ligado": True}) == "Som: ligado (M)"
    assert ef.texto_do_som({"ligado": False}) == "Som: desligado (M)"
