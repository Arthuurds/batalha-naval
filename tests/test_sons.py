"""Testes dos sons gerados por código em src/sons.py."""

import random

import pygame

from src import sons


def test_silencio_tem_a_duracao_pedida():
    """100 ms a 1000 amostras por segundo = 100 amostras zeradas."""
    assert sons.silencio(100, taxa=1000) == [0] * 100


def test_tom_respeita_duracao_e_limite_de_16_bits():
    """O tom tem o tamanho certo e nenhuma amostra passa do limite."""
    tom = sons.gerar_tom(440, 220, 200, volume=1.0, ruido=0.5, taxa=8000,
                         gerador=random.Random(1))
    assert len(tom) == 1600
    assert all(-sons.VOLUME_MAXIMO <= a <= sons.VOLUME_MAXIMO for a in tom)
    assert any(a != 0 for a in tom)


def test_misturar_soma_e_limita():
    """A mistura soma as amostras e corta o que passar do limite."""
    resultado = sons.misturar([30000, 10, 5], [30000, 20])
    assert resultado == [sons.VOLUME_MAXIMO, 30, 5]


def test_todos_os_sons_do_jogo_existem():
    """Tiro, água, acerto, afundou, vitória e derrota são gerados e não estão vazios."""
    definidos = sons.definir_sons(taxa=4000, gerador=random.Random(2))
    assert set(definidos) == set(sons.NOMES_SONS)
    for amostras in definidos.values():
        assert len(amostras) > 0


def test_bytes_repetem_a_amostra_em_cada_canal():
    """Em estéreo, cada amostra vira 2 valores de 16 bits (4 bytes)."""
    assert len(sons.amostras_para_bytes([1, 2, 3], canais=1)) == 6
    assert len(sons.amostras_para_bytes([1, 2, 3], canais=2)) == 12


def test_tocar_sem_sons_nao_quebra():
    """Sem som carregado, tocar() e tocar_pendentes() não fazem nada."""
    sons.tocar({}, "tiro")
    pendentes = ["tiro", "agua"]
    sons.tocar_pendentes({}, pendentes)
    assert pendentes == []


def test_tocar_ignora_erro_do_som():
    """Se o som falhar ao tocar, o jogo continua."""
    class SomQuebrado:
        def play(self):
            raise pygame.error("sem dispositivo de áudio")

    sons.tocar({"tiro": SomQuebrado()}, "tiro")


def test_carregar_sons_devolve_vazio_se_o_mixer_falhar(monkeypatch):
    """Sem placa de som, carregar_sons() devolve {} em vez de travar o jogo."""
    def init_quebrado():
        raise pygame.error("No available audio device")

    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)
    monkeypatch.setattr(pygame.mixer, "init", init_quebrado)
    assert sons.carregar_sons() == {}
