# Testes

Esta pasta contém os testes automatizados do projeto.

## Arquivos

- `test_tabuleiro.py`: regras do tabuleiro em `src/tabuleiro.py` (posicionar, atirar, afundar, fim de jogo, posicionamento manual) e CPU fácil e média em `src/cpu.py`.
- `test_assistente.py`: Radar IA em `src/assistente.py` (sugestão, confiança, sonar, histórico).
- `test_logica.py`: funções auxiliares em `src/funcoes.py` (pontuação, conversão de clique, precisão).
- `test_dados.py`: recorde e ranking em `src/dados.py`.
- `test_menu.py`: menu inicial em `src/menu.py` (navegação, dificuldade, Como jogar, Ranking, Sair) e ESC voltando ao menu.
- `test_fluxo_jogo.py`: fluxo da partida em `src/jogo.py` (posicionamento, dificuldade e início da batalha), simulando eventos do Pygame sem abrir janela.

## Como executar

```bash
python -m pytest
```
