# Código-fonte (`src`)

Esta pasta contém os módulos principais do jogo.

## Arquivos

- `jogo.py`: loop principal, eventos, atualização e desenho na tela.
- `menu.py`: menu inicial, tela "Como jogar" e tela de ranking.
- `config.py`: constantes globais (tela, tabuleiro, frota, regras da IA, pontuação, cores, caminhos).
- `tabuleiro.py`: regras do tabuleiro (posicionar navios, atirar, navio afundado, fim de jogo) e posicionamento manual.
- `assistente.py`: Radar IA simulado (sugestão, confiança, motivo, sonar, histórico e relatório por faixa de confiança).
- `cpu.py`: escolha do tiro da CPU (fácil e médio).
- `funcoes.py`: funções auxiliares de regra e lógica (pontuação, conversão de clique, precisão).
- `dados.py`: leitura e gravação de dados (recorde e ranking).
- `sons.py`: sons gerados por código e tocados com proteção contra falhas de áudio.
- `efeitos.py`: efeitos visuais da batalha (último tiro, navio afundado, animações, tremor).
- `sprites.py`: carregamento e recorte de spritesheet (do template, não usado pelo jogo).
