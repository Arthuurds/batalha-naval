"""Testes dos cálculos dos efeitos visuais em src/efeitos.py."""

from src import efeitos
from src.tabuleiro import criar_tabuleiro, posicionar_navio, atirar


def test_registrar_tiro_guarda_casa_resultado_e_momento():
    assert efeitos.registrar_tiro((2, 3), "agua", 500) == {
        "casa": (2, 3), "resultado": "agua", "momento": 500,
    }


def test_progresso_da_animacao():
    """Começa em 0, chega na metade e termina (None) depois da duração."""
    assert efeitos.progresso_animacao(1000, 1000, 400) == 0.0
    assert efeitos.progresso_animacao(1000, 1200, 400) == 0.5
    assert efeitos.progresso_animacao(1000, 1400, 400) is None
    assert efeitos.progresso_animacao(1000, 900, 400) == 0.0


def test_limites_do_navio_horizontal_e_vertical():
    assert efeitos.limites_do_navio([(4, 2), (4, 3), (4, 4)]) == (4, 2, 4, 4)
    assert efeitos.limites_do_navio([(1, 7), (2, 7)]) == (1, 7, 2, 7)


def test_navios_afundados_so_lista_os_que_afundaram():
    """Só o navio com todas as casas atingidas aparece para ser contornado."""
    tabuleiro = criar_tabuleiro()
    posicionar_navio(tabuleiro, "Destróier", 0, 0, 2, True)
    posicionar_navio(tabuleiro, "Cruzador", 5, 5, 3, False)
    atirar(tabuleiro, 0, 0)
    atirar(tabuleiro, 0, 1)
    atirar(tabuleiro, 5, 5)
    assert efeitos.navios_afundados(tabuleiro) == [[(0, 0), (0, 1)]]


def test_cada_resultado_tem_sua_duracao():
    """Afundar dura mais que acertar, que dura mais que cair na água."""
    assert efeitos.duracao_do_efeito("agua") < efeitos.duracao_do_efeito("acerto")
    assert efeitos.duracao_do_efeito("acerto") < efeitos.duracao_do_efeito("afundou")


def test_pulso_fica_entre_0_e_1():
    valores = [efeitos.pulso(t, 900) for t in range(0, 1800, 50)]
    assert min(valores) == 0.0
    assert all(0.0 <= v <= 1.0 for v in valores)
    assert efeitos.pulso(450, 900) == 1.0


def test_particulas_sao_as_mesmas_para_a_mesma_semente():
    """A mesma semente gera as mesmas partículas em todo quadro (sem guardar estado)."""
    a = efeitos.criar_particulas(42, 8, 1.0, 2.0)
    b = efeitos.criar_particulas(42, 8, 1.0, 2.0)
    assert a == b and len(a) == 8
    assert efeitos.criar_particulas(43, 8, 1.0, 2.0) != a


def test_gotas_sao_lancadas_para_cima():
    for dx, dy, _, _ in efeitos.criar_particulas(7, 20, 1.0, 2.0, para_cima=True):
        assert dy < 0


def test_gravidade_puxa_a_particula_para_baixo():
    """Uma partícula lançada na horizontal cai com o tempo."""
    particula = (1.0, 0.0, 2.0, 2.0)
    assert efeitos.posicao_particula(particula, 0) == (0.0, 0.0)
    x, y = efeitos.posicao_particula(particula, 1.0, gravidade=2.0)
    assert x == 2.0 and y == 1.0


def test_tremor_para_depois_do_tempo():
    assert efeitos.deslocamento_tremor(0, 1000, duracao=300) == (0, 0)
    assert efeitos.deslocamento_tremor(0, 10, intensidade=4, duracao=300) != (0, 0)


def test_navio_da_casa():
    tabuleiro = criar_tabuleiro()
    posicionar_navio(tabuleiro, "Destróier", 2, 2, 2, False)
    assert efeitos.navio_da_casa(tabuleiro, (3, 2)) == [(2, 2), (3, 2)]
    assert efeitos.navio_da_casa(tabuleiro, (0, 0)) is None
