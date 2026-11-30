# Testes

Esta pasta contém os testes automatizados do projeto.

## Arquivos

- `test_tabuleiro.py`: regras do tabuleiro em `src/tabuleiro.py` (posicionar, atirar, afundar, fim de jogo, posicionamento manual) e CPU fácil e média em `src/cpu.py`.
- `test_assistente.py`: Radar IA em `src/assistente.py` (sugestão, confiança, sonar, histórico).
- `test_logica.py`: funções auxiliares em `src/funcoes.py` (pontuação, conversão de clique, precisão).
- `test_dados.py`: recorde e ranking em `src/dados.py`.
- `test_menu.py`: menu inicial em `src/menu.py` (navegação, dificuldade, Como jogar, Ranking, Sair) e ESC voltando ao menu.
- `test_fluxo_jogo.py`: fluxo da partida em `src/jogo.py` (posicionamento, dificuldade, início da batalha, sons pedidos e último tiro de cada lado), simulando eventos do Pygame sem abrir janela.
- `test_sons.py`: geração dos sons em `src/sons.py` e funcionamento sem áudio.
- `test_efeitos.py`: cálculos dos efeitos visuais em `src/efeitos.py` (tempo das animações, partículas, tremor, navios afundados).

## Como executar

```bash
python -m pytest
```
