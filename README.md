# ⚡ Blackout - Rede Elétrica em Crise com Grafos

<p align="center">
  <img src="https://img.shields.io/badge/Status-Em_desenvolvimento-yellow?style=flat-square" alt="Status do projeto">
  <img src="https://img.shields.io/badge/Linguagem-Python-3776AB?logo=python&logoColor=white" alt="Linguagem Python">
  <img src="https://img.shields.io/badge/Biblioteca-Pygame-2E7D32" alt="Pygame">
  <img src="https://img.shields.io/badge/Estrutura-Grafo-111827" alt="Grafo">
</p>

## 📝 Descrição

O Blackout é um jogo de gestão de crise em uma rede elétrica, desenvolvido em Python com Pygame. Usinas, subestações e cidades formam um **grafo implementado manualmente**, sem uso de bibliotecas prontas de grafos. Tempestades derrubam linhas de transmissão e o jogador precisa religar a rede, com orçamento limitado, para que o maior número possível de cidades volte a ter energia.

O projeto resolve um problema real de operação de redes de infraestrutura: descobrir quais regiões ficaram isoladas depois de uma falha, quantos saltos separam cada cidade de uma fonte de energia e qual o impacto da queda de um ponto específico da rede, ajudando a decidir onde investir o reparo primeiro.

## 🎬 Apresentação em Vídeo

[Assista à apresentação final no YouTube](https://youtu.be/X5ddKK9B_Hg).

## 💡 Diferenciais Técnicos

O principal destaque do projeto é a ligação direta entre a mecânica do jogo e os algoritmos de grafos, de modo que cada ação do jogo é uma operação sobre a estrutura:

- **Grafo manual com lista de adjacência:** vértices e arestas criados e removidos em tempo de execução, conforme as linhas caem ou são religadas;
- **Busca em Largura (BFS) animada:** a energia se propaga das usinas camada por camada, e a distância em saltos de cada cidade até a fonte é calculada pela própria busca;
- **Componentes conectados:** identifica as regiões que ficam sem energia após falhas;
- **Grafo reverso:** permite responder "quais pontos dependem deste?" e medir o impacto da queda de uma subestação;
- **Interface Pygame:** mapa interativo, animação da BFS, HUD de orçamento e confiança, cidades atendidas e eventos da tempestade.

Essas abordagens tornam o comportamento dos grafos visível e demonstram na prática os conceitos estudados na disciplina.

## 🕸️ Estruturas e Algoritmos Implementados

### 🧱 Estrutura do Grafo

Representação por **lista de adjacência**, com operações de adicionar e remover vértices e arestas. A remoção de uma aresta simula a queda de uma linha de transmissão, e a inclusão simula o reparo.

### 🌊 Busca em Largura (BFS)

Parte das usinas e visita a rede por camadas. É usada para propagar a energia, marcar quais cidades estão atendidas e calcular a distância em saltos até a fonte mais próxima, com complexidade $O(V + E)$.

### 🌲 Busca em Profundidade (DFS)

Utilizada para seguir uma cadeia de dependências até o fim, identificando todos os pontos afetados em cascata quando uma subestação cai, também em $O(V + E)$.

### 🧩 Componentes Conectados

Identifica as "ilhas" da rede depois de uma falha. Em grafos direcionados, considera a conectividade fraca, ignorando o sentido das arestas para agrupar os nós isolados.

### 🔁 Grafo Reverso

Constrói o grafo com todas as arestas invertidas. Com ele, a rede responde quais usinas e subestações alimentam uma cidade e, na outra direção, quais cidades dependem de um determinado ponto.

## 🛠️ Tecnologias Utilizadas

- **Linguagem Python 3**
- **Pygame** para janela, desenho, eventos e loop do jogo
- **Grafo implementado à mão** (vértices, arestas, listas de adjacência e filas)
- **Git/GitHub** com commits graduais

## ⚙️ Como Executar

### Pré-requisito

Certifique-se de que o Python 3.10 ou superior está instalado e disponível no `PATH` do terminal.

### Passo a passo

1. Clone o repositório:

```bash
git clone https://github.com/eda2-2026/G41_Grafos_EDA2-2026.2.git
```

2. Acesse a pasta do projeto:

```bash
cd G41_Grafos_EDA2-2026.2
```

3. Instale a dependência:

```bash
python -m pip install -r requirements.txt
```

4. Execute o jogo:

```bash
python main.py
```

> Se a estrutura do projeto for dividida em mais arquivos ou pastas, o ponto de entrada continua sendo o `main.py`.

## 🧪 Como Executar os Testes

Os testes foram escritos para rodar diretamente com Python, sem instalar um framework de testes:

```bash
python test_estruturas.py
python test_grafo.py
python test_buscas.py
python test_componentes.py
python test_rede.py
python test_partida.py
```

## 📁 Organização do Projeto

- `estruturas.py`: fila FIFO e pilha LIFO implementadas manualmente;
- `grafo.py`: grafo direcionado ou não direcionado com lista de adjacência;
- `buscas.py`: BFS, DFS iterativa, distâncias e reconstrução de caminhos;
- `componentes.py`: componentes conectados e construção do grafo reverso;
- `rede.py`: nós, linhas, distribuição de energia e geração do mapa;
- `partida.py`: regras da partida, tempestades, reparos, orçamento, pontuação e confiança;
- `main.py`: interface e loop do jogo em Pygame;
- `test_*.py`: testes da lógica e das estruturas.

## 🎮 Como Jogar

- Clique em uma linha vermelha caída para tentar **repará-la**; o custo depende dos nós ligados e é descontado do orçamento;
- A animação da BFS mostra a propagação da energia a partir das usinas;
- Clique em um nó, como uma subestação, para consultar os nós que dependem dele;
- Pressione `Enter` para encerrar a rodada: a pontuação, a receita e a confiança são atualizadas, e uma nova tempestade pode derrubar linhas;
- Pressione `Espaço` para pausar ou continuar a animação da BFS;
- Pressione `T` ou clique em `TUTORIAL` para abrir o guia rápido; `T` ou `Esc` fecha o guia;
- Pressione `N` para iniciar uma nova partida e `Esc` para sair;
- Mantenha o máximo de cidades atendidas pelo maior número de rodadas. A partida termina quando a confiança chega a zero.

## 🧪 Funcionalidades do Sistema

- Criação e remoção de vértices e arestas do grafo;
- Propagação de energia por BFS a partir das usinas;
- Cálculo da distância em saltos até a fonte mais próxima;
- Identificação das regiões isoladas (componentes conectados);
- Análise de impacto de uma falha com DFS e grafo reverso;
- Tempestades que derrubam linhas e orçamento de reparo;
- Pontuação por cidades atendidas e rodadas sobrevividas;
- Testes dos algoritmos independentes da interface.

## 🌐 Prints do Jogo

### Partida e Rede Elétrica
<p align="center">
    <img src="assets/jogo.png" alt="Partida com a rede elétrica, linhas caídas e painel de orçamento" width="800">
</p>

### Propagação da Energia (BFS)
<p align="center">
    <img src="assets/bfs.png" alt="Animação da BFS propagando energia pela rede" width="800">
</p>

### Regiões sem Energia
<p align="center">
    <img src="assets/ilhas.png" alt="Rede após várias tempestades, com linhas caídas e cidades sem energia" width="800">
</p>

## 📝 Política de Commits (Conventional Commits)

O repositório segue um histórico de **commits graduais obrigatórios**, registrando cada etapa do desenvolvimento de maneira clara e rastreável. As implementações, correções e documentação devem ser organizadas em commits pequenos e objetivos.

As mensagens devem utilizar as seguintes tags padronizadas:

- `feat:` novas implementações;
- `fix:` correções de bugs e ajustes de comportamento;
- `docs:` atualizações no README ou comentários;
- `refactor:` melhorias estruturais sem alterar a funcionalidade.

Exemplos:

```text
feat: implementa grafo com lista de adjacencia
feat: adiciona busca em largura com distancia em saltos
fix: corrige remocao de aresta em grafo nao direcionado
docs: atualiza instrucoes de execucao
refactor: separa logica do grafo da interface do jogo
```

## 👤 Autores

<p align="center">
    <img src="assets/Profile.jpg" alt="Foto de Bernardo Watanabe Venzi" width="220">
</p>

- **Nome:** Bernardo Watanabe Venzi
- **Matrícula:** 232001120

## 🎓 Contexto Acadêmico

Trabalho da disciplina de **Estruturas de Dados 2**, turma 2026.2, referente ao Módulo 4 (Grafos).
