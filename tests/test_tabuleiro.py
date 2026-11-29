import random

from src.config import FROTA
from src.tabuleiro import (
    criar_tabuleiro,
    calcular_casas,
    posicao_valida,
    posicionar_navio,
    posicionar_frota_aleatoria,
    atirar,
    frota_destruida,
    navios_restantes,
    casas_sem_tiro,
    AGUA,
    criar_posicionamento,
    posicionamento_concluido,
    navio_atual,
    girar_navio,
    previa_posicionamento,
    confirmar_posicionamento,
    desfazer_posicionamento,
    completar_aleatorio,
)
from src.cpu import (
    escolher_tiro_cpu,
    escolher_tiro_cpu_medio,
    escolher_tiro,
    alvos_cpu,
    FACIL,
    MEDIO,
)


def test_tabuleiro_comeca_vazio():
    """Tabuleiro novo: 10x10, sem navios e sem tiros."""
    tab = criar_tabuleiro()
    assert len(tab["grade"]) == 10
    assert len(tab["grade"][0]) == 10
    assert tab["navios"] == []
    assert tab["tiros"] == set()


def test_calcular_casas_horizontal_e_vertical():
    """Navio horizontal anda nas colunas; vertical anda nas linhas."""
    assert calcular_casas(2, 3, 3, True) == [(2, 3), (2, 4), (2, 5)]
    assert calcular_casas(2, 3, 3, False) == [(2, 3), (3, 3), (4, 3)]


def test_navio_nao_pode_sair_do_tabuleiro():
    """Porta-avioes (5) a partir da coluna 8 nao cabe na horizontal."""
    tab = criar_tabuleiro()
    assert posicao_valida(tab, 0, 8, 5, True) is False
    assert posicionar_navio(tab, "Porta-aviões", 0, 8, 5, True) is False


def test_navios_nao_podem_se_sobrepor():
    """Um navio nao pode ocupar casa de outro navio."""
    tab = criar_tabuleiro()
    assert posicionar_navio(tab, "Cruzador", 2, 2, 3, True) is True
    assert posicionar_navio(tab, "Submarino", 0, 3, 3, False) is False


def test_frota_aleatoria_valida():
    """A frota aleatoria tem 5 navios, 17 casas ocupadas e nenhuma sobreposicao."""
    tab = criar_tabuleiro()
    posicionar_frota_aleatoria(tab, FROTA, random.Random(42))
    assert len(tab["navios"]) == 5

    ocupadas = set()
    for navio in tab["navios"]:
        for casa in navio["casas"]:
            assert casa not in ocupadas
            ocupadas.add(casa)
    assert len(ocupadas) == 17


def test_tiro_na_agua_e_repetido():
    """Tiro na agua retorna 'agua'; repetir a casa retorna 'repetido'."""
    tab = criar_tabuleiro()
    assert atirar(tab, 5, 5) == ("agua", None)
    assert atirar(tab, 5, 5) == ("repetido", None)


def test_tiro_fora_do_tabuleiro():
    """Coordenada inexistente e invalida."""
    tab = criar_tabuleiro()
    assert atirar(tab, 10, 0) == ("invalido", None)
    assert atirar(tab, -1, 3) == ("invalido", None)


def test_acertar_e_afundar_navio():
    """Atingir todas as casas de um navio deve afunda-lo."""
    tab = criar_tabuleiro()
    posicionar_navio(tab, "Destróier", 0, 0, 2, True)
    assert atirar(tab, 0, 0) == ("acerto", "Destróier")
    assert atirar(tab, 0, 1) == ("afundou", "Destróier")


def test_fim_de_jogo_quando_frota_destruida():
    """frota_destruida so e verdadeiro depois de afundar todos os navios."""
    tab = criar_tabuleiro()
    posicionar_navio(tab, "Destróier", 0, 0, 2, True)
    posicionar_navio(tab, "Submarino", 5, 5, 3, False)
    assert frota_destruida(tab) is False
    assert navios_restantes(tab) == 2

    for linha, coluna in [(0, 0), (0, 1), (5, 5), (6, 5), (7, 5)]:
        atirar(tab, linha, coluna)

    assert navios_restantes(tab) == 0
    assert frota_destruida(tab) is True


def test_cpu_nunca_repete_tiro():
    """Em 100 tiros a CPU deve cobrir as 100 casas sem repetir nenhuma."""
    tab = criar_tabuleiro()
    gerador = random.Random(7)
    for _ in range(100):
        casa = escolher_tiro_cpu(tab, gerador)
        resultado, _ = atirar(tab, casa[0], casa[1])
        assert resultado != "repetido"
    assert casas_sem_tiro(tab) == []
    assert escolher_tiro_cpu(tab, gerador) is None


# ---------------------------------------------------------------------------
# CPU nivel medio
# ---------------------------------------------------------------------------

def tiros_para_vencer(dificuldade, semente):
    """Simula a CPU atirando ate afundar uma frota; falha se repetir tiro."""
    gerador = random.Random(semente)
    tab = criar_tabuleiro()
    posicionar_frota_aleatoria(tab, FROTA, gerador)
    tiros = 0
    while not frota_destruida(tab):
        casa = escolher_tiro(tab, dificuldade, gerador)
        resultado, _ = atirar(tab, casa[0], casa[1])
        assert resultado not in ("repetido", "invalido")
        tiros += 1
    return tiros


def test_cpu_media_nunca_repete_tiro():
    """Em 100 tiros a CPU media cobre as 100 casas e depois retorna None."""
    tab = criar_tabuleiro()
    gerador = random.Random(1)
    for _ in range(100):
        casa = escolher_tiro_cpu_medio(tab, gerador)
        resultado, _ = atirar(tab, casa[0], casa[1])
        assert resultado != "repetido"
    assert escolher_tiro_cpu_medio(tab, gerador) is None


def test_cpu_media_ataca_vizinhos_apos_acerto():
    """Depois de um acerto, os alvos sao as 4 casas vizinhas."""
    tab = criar_tabuleiro()
    posicionar_navio(tab, "Cruzador", 4, 4, 3, True)
    atirar(tab, 4, 5)
    assert set(alvos_cpu(tab)) == {(3, 5), (5, 5), (4, 4), (4, 6)}


def test_cpu_media_segue_a_linha_de_acertos():
    """Com dois acertos em linha, a CPU ataca as pontas dessa linha."""
    tab = criar_tabuleiro()
    posicionar_navio(tab, "Cruzador", 4, 4, 3, True)
    atirar(tab, 4, 5)
    atirar(tab, 4, 4)
    assert set(alvos_cpu(tab)) == {(4, 3), (4, 6)}


def test_cpu_media_sem_alvo_depois_de_afundar():
    """Navio afundado deixa de ser alvo."""
    tab = criar_tabuleiro()
    posicionar_navio(tab, "Destróier", 4, 4, 2, True)
    atirar(tab, 4, 4)
    atirar(tab, 4, 5)
    assert alvos_cpu(tab) == []


def test_cpu_media_respeita_o_canto():
    """Acerto no canto: so os vizinhos que existem no tabuleiro."""
    tab = criar_tabuleiro()
    posicionar_navio(tab, "Destróier", 0, 0, 2, True)
    atirar(tab, 0, 0)
    assert set(alvos_cpu(tab)) == {(1, 0), (0, 1)}


def test_cpu_media_e_mais_forte_que_a_facil():
    """Em media, a CPU media precisa de bem menos tiros para vencer."""
    facil = sum(tiros_para_vencer(FACIL, s) for s in range(50)) / 50
    medio = sum(tiros_para_vencer(MEDIO, s) for s in range(50)) / 50
    assert medio < facil - 20


def test_dificuldade_invalida():
    """Dificuldade desconhecida gera erro."""
    try:
        escolher_tiro(criar_tabuleiro(), "impossivel")
        assert False, "deveria gerar ValueError"
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# Posicionamento manual
# ---------------------------------------------------------------------------

def test_posicionamento_comeca_pelo_primeiro_navio():
    """O primeiro navio da frota e o porta-avioes, na horizontal."""
    pos = criar_posicionamento(FROTA)
    assert navio_atual(pos) == ("Porta-aviões", 5)
    assert pos["horizontal"] is True
    assert posicionamento_concluido(pos) is False


def test_previa_fora_do_tabuleiro():
    """A previa mostra so as casas visiveis e indica posicao invalida."""
    tab = criar_tabuleiro()
    pos = criar_posicionamento(FROTA)
    casas, valido = previa_posicionamento(tab, pos, 0, 7)
    assert casas == [(0, 7), (0, 8), (0, 9)]
    assert valido is False


def test_confirmar_posicao_invalida_nao_muda_nada():
    """Clique em posicao invalida nao coloca navio nem avanca."""
    tab = criar_tabuleiro()
    pos = criar_posicionamento(FROTA)
    assert confirmar_posicionamento(tab, pos, 0, 7) is False
    assert pos["indice"] == 0
    assert tab["navios"] == []


def test_confirmar_e_girar():
    """Coloca o porta-avioes na horizontal e o proximo navio na vertical."""
    tab = criar_tabuleiro()
    pos = criar_posicionamento(FROTA)
    assert confirmar_posicionamento(tab, pos, 0, 0) is True
    girar_navio(pos)
    assert previa_posicionamento(tab, pos, 0, 2)[1] is False   # em cima do porta-avioes
    assert confirmar_posicionamento(tab, pos, 1, 0) is True
    assert tab["navios"][1]["casas"] == [(1, 0), (2, 0), (3, 0), (4, 0)]
    assert pos["indice"] == 2


def test_desfazer_posicionamento():
    """Desfazer remove o ultimo navio e volta o indice."""
    tab = criar_tabuleiro()
    pos = criar_posicionamento(FROTA)
    assert desfazer_posicionamento(tab, pos) is False
    confirmar_posicionamento(tab, pos, 0, 0)
    confirmar_posicionamento(tab, pos, 2, 0)
    assert desfazer_posicionamento(tab, pos) is True
    assert pos["indice"] == 1
    assert len(tab["navios"]) == 1
    assert tab["grade"][2][0] == AGUA


def test_completar_aleatorio_termina_a_frota():
    """Completar aleatorio coloca os navios que faltam sem sobreposicao."""
    tab = criar_tabuleiro()
    pos = criar_posicionamento(FROTA)
    confirmar_posicionamento(tab, pos, 0, 0)
    completar_aleatorio(tab, pos, random.Random(3))
    assert posicionamento_concluido(pos) is True
    assert navio_atual(pos) is None
    ocupadas = [casa for navio in tab["navios"] for casa in navio["casas"]]
    assert len(tab["navios"]) == 5
    assert len(ocupadas) == len(set(ocupadas)) == 17


def test_nada_muda_depois_de_concluir():
    """Com a frota completa, nao e possivel colocar mais navios."""
    tab = criar_tabuleiro()
    pos = criar_posicionamento(FROTA)
    completar_aleatorio(tab, pos, random.Random(4))
    assert confirmar_posicionamento(tab, pos, 9, 9) is False
    assert previa_posicionamento(tab, pos, 0, 0) == ([], False)
