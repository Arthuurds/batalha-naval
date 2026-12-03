# Batalha Naval: Radar IA

Projeto final da disciplina de Introdução a Algoritmos/Programação, do curso de Engenharia de Software da PUC Minas (Coração Eucarístico), desenvolvido com **Python e Pygame**.

Tema da disciplina: **Inteligência Artificial no Cotidiano: Aplicações e Uso Responsável**.
Recorte do grupo: **confiabilidade de sistemas inteligentes**, ou seja, assistentes de IA podem errar mesmo quando parecem confiantes.

## Integrantes do grupo

| Nome | Matrícula |
|------|-----------|
| Arthur Filipe Silva Dornas | 930592 |
| Diego Emanuel Oliveira Marques | 931449 |
| Wyatt Nicolas Sperber Lopes de Carvalho | 931271 |

Engenharia de Software – 1º período – Noturno.


![Tela da batalha](docs/imagens/batalha.png)

## Descrição do jogo

Uma Batalha Naval contra o computador. O jogo abre em um **menu inicial** (Jogar, Dificuldade, Ranking, Como jogar e Sair). Na partida, a tela mostra dois tabuleiros 10×10: à esquerda a sua frota, à direita a frota inimiga, escondida. Antes da batalha você posiciona seus navios com o mouse (ou automaticamente) e a CPU pode jogar no nível **Fácil** (tiros aleatórios) ou **Médio** (depois de acertar, caça o navio pelas casas vizinhas). Depois os lados se alternam disparando até que uma das frotas seja afundada.

O diferencial é o **Radar IA**. A cada turno, um assistente de IA simulado sugere uma casa (marcada em amarelo) com um **percentual de confiança** e um **motivo** (por exemplo, "vizinha de um acerto seu" ou "região ainda não explorada"). A sugestão **nem sempre está certa**: a IA é *superconfiante*, ou seja, confiança maior indica uma chance um pouco maior de acerto, mas a chance real é sempre menor do que o percentual exibido. Você pode:

- **seguir a IA** (ESPAÇO): é rápido, mas se ela errar e você não tiver conferido, perde pontos;
- **verificar com o sonar** (V): descobre se a sugestão está certa sem gastar o tiro, mas só tem 3 usos (afundar um navio devolve 1);
- **ignorar a IA** e escolher a casa você mesmo (clique).

## Como o tema aparece no jogo

O tema **IA no Cotidiano e Uso Responsável** muda as regras e as decisões do jogo, e não só o visual:

| Aspecto de uso responsável | Como aparece no jogo |
|----------------------------|----------------------|
| Confiabilidade | A IA erra com frequência, inclusive com confiança alta. Seguir sem conferir e errar custa −10 pontos. |
| Análise crítica dos resultados | O sonar permite conferir antes de agir, mas é limitado: o jogador precisa decidir quando vale a pena verificar. |
| Transparência | Cada sugestão mostra um motivo, e o painel mostra o histórico real de acertos da IA durante a partida. |
| Calibração (promessa x resultado) | A tela final compara a confiança anunciada com o acerto real, por faixa (50–69%, 70–84%, 85–95%). |
| Explicação não é garantia | A tela "Como jogar" avisa que uma explicação convincente também pode estar errada. |

## Objetivo do jogador

Afundar os 5 navios da CPU antes que ela afunde os seus, fazendo a maior pontuação possível.

## Regras do jogo

- Cada lado tem 5 navios: porta-aviões (5 casas), encouraçado (4), cruzador (3), submarino (3) e destróier (2). O jogador posiciona os seus; a CPU posiciona os dela aleatoriamente.
- Os turnos se alternam, com um tiro por vez. Não é possível atirar duas vezes na mesma casa.
- Acerto: **+10 pontos**. Afundar um navio: **+20 de bônus**.
- Seguir a sugestão da IA **sem verificar** e cair na água: **−10 pontos**.
- O sonar tem **3 usos**; afundar um navio devolve 1 uso (máximo de 3).
- **Vitória:** afundar toda a frota da CPU. **Derrota:** ter toda a sua frota afundada.
- O recorde de pontos fica salvo em `data/recorde.txt` ao fim de qualquer partida (vitória ou derrota).
- Se a pontuação entrar no top 5, você digita seu nome e o resultado vai para `data/ranking.txt`, com a dificuldade da partida (desempate pela precisão).

## Controles

**Menu:**

| Ação | Comando |
|------|---------|
| Escolher opção | Setas `↑`/`↓` ou mouse |
| Confirmar | `ENTER` ou clique |
| Trocar a dificuldade | Opção "Dificuldade", setas `←`/`→` ou `D` |
| Voltar (Como jogar / Ranking) | `ESC`, `ENTER` ou clique |
| Sair do jogo | `ESC` ou opção "Sair" |

**Antes da batalha (posicionamento):**

| Ação | Comando |
|------|---------|
| Colocar navio | Clique esquerdo no seu tabuleiro |
| Girar navio | `R` ou clique direito |
| Posicionar o resto automaticamente | `A` |
| Desfazer o último navio | `BACKSPACE` |
| Trocar a dificuldade (Fácil/Médio) | `D` |
| Começar a batalha | `ENTER` |

**Durante a batalha:**

| Ação | Comando |
|------|---------|
| Atirar | Clique esquerdo em uma casa do tabuleiro inimigo |
| Seguir a sugestão da IA | `ESPAÇO` |
| Verificar a sugestão com o sonar | `V` |
| Digitar nome no ranking (tela final) | Teclado + `ENTER` |
| Jogar de novo (tela final) | `R` |
| Voltar ao menu | `ESC` |
| Ligar/desligar o som (menu e partida) | `M` |

**Legenda do tabuleiro inimigo:** quadrado amarelo com `?` = sugestão da IA; borda laranja = sonar confirmou navio; círculo cinza = sonar mostrou água; bolinha branca = tiro na água; vermelho com X = acerto; vermelho escuro com contorno laranja = navio afundado; mira ciano nos cantos = último tiro de cada lado (também no seu tabuleiro).

**Sons e animações:** cada tiro tem som (tiro, água, acerto, afundou) e uma animação curta: respingo na água, explosão no acerto e explosões ao longo do navio, com onda de choque e um leve tremor, quando ele afunda. Vitória e derrota também têm som. Se o computador não tiver som disponível, o jogo continua normalmente, em silêncio.

## Telas

| Menu | Como jogar |
|------|------------|
| ![Menu](docs/imagens/menu.png) | ![Como jogar](docs/imagens/como_jogar.png) |

| Batalha | Fim de partida |
|---------|----------------|
| ![Batalha](docs/imagens/batalha.png) | ![Fim de partida](docs/imagens/fim.png) |

## Estrutura do projeto

- `main.py`: ponto de entrada da aplicação.
- `src/config.py`: constantes (tela, tabuleiro, frota, regras da IA, pontuação, cores, caminhos).
- `src/jogo.py`: loop principal (alterna menu e partida), eventos, atualização do estado e desenho da partida.
- `src/menu.py`: menu inicial, tela "Como jogar" e tela de ranking.
- `src/tabuleiro.py`: regras do tabuleiro (posicionar, atirar, afundar, fim de jogo) e posicionamento manual.
- `src/assistente.py`: Radar IA simulado (sugestão, confiança superconfiante, motivo, sonar, histórico e relatório por faixa de confiança).
- `src/cpu.py`: jogadas da CPU (nível fácil e médio).
- `src/funcoes.py`: funções auxiliares (pontuação, conversão de clique, precisão, nome do ranking).
- `src/dados.py`: leitura e gravação do recorde e do ranking.
- `src/sons.py`: sons gerados por código (tiro, água, acerto, afundou, vitória, derrota), com proteção para o jogo seguir sem som se o áudio falhar.
- `src/efeitos.py`: efeitos visuais (último tiro destacado, navio afundado contornado, animações de respingo e explosão, tremor da tela).
- `src/sprites.py`: função do template para recortar sprites (não usada; mantida do template).
- `assets/`: imagens, fontes e sons.
- `data/`: arquivos persistentes (recorde e ranking).
- `tests/`: testes unitários com `pytest`.
- `pytest.ini`: configuração para rodar os testes com `pytest` a partir da raiz.
- `docs/`: documentação, incluindo a proposta (`docs/proposta.MD`) e as imagens das telas (`docs/imagens/`).

**Conceitos da disciplina usados:** variáveis, entrada e saída (teclado, mouse e tela), condicionais, laços, listas (frota, ranking), matrizes (tabuleiro), dicionários (estado da partida, navios, sugestão da IA), tuplas (coordenadas), conjuntos (tiros e acertos), funções, modularização, leitura e escrita de arquivos, docstrings e testes com `pytest`.

## Como executar o projeto

É necessário ter o **Python 3** instalado.

```bash
git clone https://github.com/Arthuurds/batalha-naval.git
cd batalha-naval
python -m pip install -r requirements.txt
python main.py
```

## Como executar os testes

```bash
python -m pytest
```

## Recursos externos

- `assets/sons/la_ele.mp3`: áudio do meme "Lá ele", fornecido pelo grupo, usado na brincadeira do fim de partida ("Você quer tentar dar seu melhor?").

- [Pygame](https://www.pygame.org/) (licença LGPL) e [pytest](https://pytest.org/) (licença MIT).
- Fonte padrão do Pygame. Nenhuma imagem, som ou fonte externa foi usada: tudo é desenhado com formas geométricas, e os sons são gerados por código em `src/sons.py` (ondas, ruído filtrado e eco).
- O arquivo `assets/imagens/spritesheet.bmp` e o módulo `src/sprites.py` vieram do template da disciplina e não são usados pelo jogo.

## Divisão do trabalho

| Integrante | Frente |
|------------|--------|
| Arthur Filipe Silva Dornas | Repositório, organização da documentação e divisão de tarefas. Versão final: sons gerados por código (`src/sons.py`) e efeitos visuais da batalha (`src/efeitos.py`), integrados ao `src/jogo.py`, com testes |
| Diego Emanuel Oliveira Marques | Regras do tabuleiro e CPU (`src/tabuleiro.py`, `src/cpu.py`): CPU nível médio e posicionamento manual. Versão final: tecla M para ligar e desligar o som |
| Wyatt Nicolas Sperber Lopes de Carvalho | Protótipo e loop principal, Radar IA, pontuação e dados (`src/jogo.py`, `src/assistente.py`, `src/funcoes.py`, `src/dados.py`, `tests/`). Versão final: menu, "Como jogar", IA explicável, relatório de confiabilidade e ranking com dificuldade |

O detalhamento está na seção 18 de `docs/proposta.MD`.

## Andamento

- [x] Proposta inicial (`docs/proposta.MD`)
- [x] **PC02 (protótipo executável):** janela do Pygame, loop principal, tabuleiros, tiros, CPU, Radar IA com sonar e penalidade, vitória/derrota, recorde, ranking com nome e testes
- [x] Posicionamento manual dos navios e CPU nível médio
- [x] **Versão final:** menu inicial, tela "Como jogar" e tela de ranking
- [x] **Versão final:** IA explicável (motivo de cada sugestão) e relatório de acerto da IA por faixa de confiança
- [x] **Versão final:** ranking com a dificuldade da partida
- [x] **Versão final:** sons e feedback visual
- [x] **Versão final:** tecla M para ligar e desligar o som
