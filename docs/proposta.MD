# Proposta do Jogo

Proposta do grupo para o projeto final, desenvolvido com **Python e Pygame**.
*Atualizada para a **versão final** (Semana 3): menu inicial com tela "Como jogar" e ranking, IA explicável (motivo de cada sugestão), relatório de acerto da IA por faixa de confiança, ranking com dificuldade, posicionamento manual e CPU nível médio integrados ao jogo. Histórico: no PC02 foram definidos o tema, o Radar IA, o ranking com nome e o equilíbrio da IA.*

## 1. Nome provisório do jogo

**Nome:**

> Batalha Naval: Radar IA

## 2. Integrantes do grupo

- Nome 1: Arthur Filipe Silva Dornas – 930592
- Nome 2: Diego Emanuel Oliveira Marques – 931449
- Nome 3: Wyatt Nicolas Sperber Lopes de Carvalho – 931271

## 3. Tema escolhido

**Tema:**

> Confiabilidade de sistemas inteligentes: assistentes de IA podem errar, inclusive quando mostram alta confiança, e por isso é importante conferir os resultados antes de agir (uso responsável, transparência e análise crítica).

**Como esse tema se relaciona com o jogo?**

> A cada turno, um assistente de IA (o "Radar IA") sugere uma casa do tabuleiro inimigo e mostra um percentual de confiança. A IA é superconfiante: a chance real de acerto é sempre menor do que o percentual exibido. Cada sugestão vem com um motivo, e o painel mostra o histórico real de acertos da IA (transparência). O jogador escolhe entre seguir a IA, conferir com o sonar (usos limitados) ou decidir sozinho. Seguir a IA sem verificar e cair na água tira pontos, e a tela final mostra quantas vezes o jogador confiou na IA, quantas vezes ela errou e o acerto real dela em cada faixa de confiança anunciada (promessa x resultado).

## 4. Tipo de jogo

**Tipo escolhido:**

> Estratégia por turnos em tabuleiro (Batalha Naval), jogador contra o computador.

## 5. Descrição geral do jogo

**Descrição:**

> O jogo abre em um menu inicial (Jogar, Dificuldade, Ranking, Como jogar, Sair). Na partida, a tela mostra dois tabuleiros 10×10: à esquerda, a frota do jogador; à direita, o tabuleiro da CPU, com os navios escondidos. Antes da batalha, o jogador posiciona seus navios com o mouse (ou automaticamente) e escolhe a dificuldade da CPU (fácil ou médio). Na sua vez, o jogador clica em uma casa do tabuleiro inimigo para atirar, ou segue a sugestão do Radar IA, destacada em amarelo com o percentual de confiança e o motivo da sugestão. Antes de atirar, ele pode usar o sonar para conferir se a sugestão está certa. Depois a CPU atira no tabuleiro do jogador. Cada tiro mostra se foi água, acerto ou se o navio afundou.

## 6. Objetivo do jogador

**Objetivo:**

> Afundar todos os navios da CPU antes que ela afunde os seus, fazendo a maior pontuação possível e usando a IA de forma crítica.

## 7. Regras principais

- Regra 1: Cada lado tem 5 navios (tamanhos 5, 4, 3, 3 e 2), na horizontal ou vertical, sem sair do tabuleiro e sem se sobrepor.
- Regra 2: Os turnos se alternam, com um tiro por vez. Não é permitido atirar duas vezes na mesma casa.
- Regra 3: Acertar um navio vale +10 pontos, e afundar um navio dá +20 de bônus.
- Regra 4: A cada turno o Radar IA sugere uma casa com um percentual de confiança. Seguir a sugestão sem verificar e cair na água custa −10 pontos.
- Regra 5: O sonar confere se a sugestão da IA está certa, sem gastar o tiro. Ele tem 3 usos por partida, e afundar um navio devolve 1 uso.

## 8. Condição de vitória

**Condição de vitória:**

> O jogador vence ao afundar os 5 navios da CPU. Ao fim de qualquer partida, vitória ou derrota, se a pontuação superar o recorde, ela é salva em `data/recorde.txt`.

## 9. Condição de derrota ou encerramento

**Condição de derrota ou encerramento:**

> O jogador perde quando a CPU afunda todos os seus navios. A tecla ESC volta ao menu a qualquer momento (e no menu encerra o jogo). Ao fim da partida aparece um resumo (pontos, precisão, vezes que seguiu a IA, quantas vezes ela errou e o acerto real da IA por faixa de confiança), o ranking, e a tecla R começa uma nova partida.

## 10. Elementos previstos no jogo

- **Personagem ou elemento principal:** a frota do jogador e a mira (mouse) sobre o tabuleiro inimigo.
- **Obstáculos ou desafios:** a frota escondida da CPU, a CPU que também ataca e o Radar IA, que ajuda mas nem sempre acerta.
- **Itens ou objetos de interação (se houver):** menu inicial, casas dos tabuleiros, sugestão da IA (marcador amarelo, com confiança e motivo) e sonar (marcador laranja para navio confirmado, círculo cinza para água confirmada).
- **Pontuação, vidas, tempo ou progresso:** pontos, recorde, tiros, acertos, precisão, navios restantes de cada lado, usos de sonar restantes, histórico de acertos da IA, relatório por faixa de confiança e ranking top 5 com nome e dificuldade.

## 11. Controles previstos

**Controles:**

> Menu: setas ou mouse para escolher, ENTER ou clique para confirmar. Posicionamento: clique esquerdo para colocar o navio, R ou clique direito para girar, A para completar automaticamente, BACKSPACE para desfazer, D para trocar a dificuldade e ENTER para começar. Batalha: clique esquerdo no tabuleiro inimigo para atirar, ESPAÇO para atirar na casa sugerida pela IA e V para verificar a sugestão com o sonar. R: jogar de novo (na tela final). ESC: voltar ao menu.

## 12. Principais dificuldades esperadas

- Dificuldade 1: Converter o clique do mouse (pixels) em linha e coluna e desenhar os dois tabuleiros e o painel com Pygame.
- Dificuldade 2: Equilibrar a mecânica da IA (chance de acerto, confiança exibida, penalidade e número de sonares) para que confiar às cegas não compense, mas a IA continue útil.
- Dificuldade 3: Organizar o código em módulos testáveis e integrar o trabalho dos três integrantes pelo GitHub.

## 13. Escopo mínimo para a entrega final

**Escopo mínimo:**

> *(Escopo mínimo planejado no início; todo ele foi entregue, além das melhorias da seção 14.)* Dois tabuleiros 10×10; frotas posicionadas automaticamente; turnos alternados com tiro pelo mouse; indicação de água, acerto e afundado; CPU atirando aleatoriamente sem repetir casas; Radar IA com sugestão, confiança, sonar e penalidade; pontuação e recorde salvos em arquivo; tela de vitória ou derrota com resumo do uso da IA; testes com `pytest` para as funções de lógica.

## 14. Possíveis melhorias, caso haja tempo

- Melhoria 1: Posicionamento manual dos navios com o mouse (tecla R para girar). *Implementada.*
- Melhoria 2: CPU nível médio, que ataca as casas vizinhas depois de um acerto, e escolha de dificuldade em um menu inicial. *Implementada: CPU média e menu inicial com escolha de dificuldade.*
- Melhoria 3: Sons de tiro e explosão e feedback visual. *Implementada: sons gerados por código e animações dos tiros.* Também foram implementados o ranking com nome e dificuldade, a tela "Como jogar", a IA explicável e o relatório de confiabilidade.

## 15. Organização do código

| Arquivo | Responsabilidade |
|---------|------------------|
| `main.py` | Ponto de entrada (`python main.py`). |
| `src/config.py` | Constantes: tela, tabuleiro, frota, regras da IA, pontuação, cores e caminhos. |
| `src/jogo.py` | Loop principal do Pygame (alterna menu e partida): eventos, atualização do estado e desenho da partida. |
| `src/menu.py` | Menu inicial, tela "Como jogar" e tela de ranking. |
| `src/tabuleiro.py` | Regras do tabuleiro: posicionar navios, atirar, navio afundado, fim de jogo e posicionamento manual. |
| `src/assistente.py` | Radar IA simulado: sugestão, confiança, motivo, sonar, histórico de acertos e relatório por faixa de confiança. |
| `src/cpu.py` | Escolha do tiro da CPU (fácil: aleatório; médio: ataca vizinhas após acerto). |
| `src/funcoes.py` | Funções auxiliares: pontuação, conversão de clique em casa e precisão. |
| `src/dados.py` | Leitura e gravação do recorde e do ranking em arquivo. |
| `tests/` | Testes com `pytest` das funções de lógica, do menu e do fluxo da partida. |

Estruturas de dados usadas: matriz (lista de listas) para o tabuleiro, dicionários para o tabuleiro, os navios, a sugestão da IA e o estado da partida, tuplas para as coordenadas, conjuntos para tiros e acertos, e lista de tuplas para a frota.

## 16. Recursos utilizados

- Biblioteca **Pygame** (desenho, eventos e janela) e **pytest** (testes).
- Fonte padrão do Pygame. Os elementos são desenhados com formas geométricas e os sons do jogo são gerados por código; o único recurso externo é o áudio `assets/sons/la_ele.mp3`, registrado no `README.md`.
- Qualquer recurso externo adicionado depois será registrado no `README.md`, com origem e licença.

## 17. Declaração de originalidade

Declaramos que este projeto é de autoria do grupo, desenvolvido a partir do template oficial da disciplina. A ideia da Batalha Naval é um jogo clássico de domínio público, e a mecânica do Radar IA, as regras de pontuação e a implementação foram criadas pelo grupo. Materiais de consulta e recursos externos usados serão citados no `README.md`.

## 18. Divisão de tarefas

O trabalho foi dividido em três frentes, uma por integrante. A integração é feita pelo GitHub, com uma branch e um pull request para cada parte.

| Integrante | Frente | Arquivos principais | Entregue até o PC02 | Versão final |
|------------|--------|---------------------|---------------------|------------------|
| Arthur Filipe Silva Dornas | Repositório, documentação e interface das melhorias | `README.md`, `docs/`, READMEs das pastas | Criação do repositório a partir do template, proposta e README atualizados para o PC02, organização da divisão de tarefas | Sons gerados por código (tiro, água, acerto, afundou, vitória, derrota) em `src/sons.py` e feedback visual (último tiro destacado, navio afundado contornado, animações e tremor) em `src/efeitos.py`, integrados ao `jogo.py`, com testes; revisão da documentação |
| Diego Emanuel Oliveira Marques | Regras do tabuleiro e CPU | `src/tabuleiro.py`, `src/cpu.py` | CPU nível médio (ataca vizinhas após acerto) e lógica do posicionamento manual (girar, desfazer, completar aleatório) | Tecla M para ligar e desligar o som (no menu e na partida), com testes |
| Wyatt Nicolas Sperber Lopes de Carvalho | Protótipo, Radar IA, pontuação e dados | `src/jogo.py`, `src/assistente.py`, `src/funcoes.py`, `src/dados.py`, `tests/` | Janela e loop principal, Radar IA com sonar e penalidade, histórico da IA, ranking com nome, equilíbrio da IA, recorde e testes | Integração do posicionamento manual e da dificuldade no `jogo.py`; menu inicial, "Como jogar" e tela de ranking (`src/menu.py`); IA explicável (motivo de cada sugestão); relatório de acerto da IA por faixa de confiança; ranking com dificuldade; README e proposta finais; testes |
