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

Assista à apresentação completa do projeto no YouTube:

[![Apresentação do Blackout](https://img.shields.io/badge/▶_Assistir_no_YouTube-red?logo=youtube&logoColor=white&style=for-the-badge)](<LINK_DO_VIDEO>)

## 💡 Diferenciais Técnicos

O principal destaque do projeto é a ligação direta entre a mecânica do jogo e os algoritmos de grafos, de modo que cada ação do jogo é uma operação sobre a estrutura:

- **Grafo manual com lista de adjacência:** vértices e arestas criados e removidos em tempo de execução, conforme as linhas caem ou são religadas;
- **Busca em Largura (BFS) animada:** a energia se propaga das usinas camada por camada, e a distância em saltos de cada cidade até a fonte é calculada pela própria busca;
- **Componentes conectados:** as regiões isoladas pela falta de linhas aparecem destacadas na tela, cada uma com uma cor;
- **Grafo reverso:** permite responder "quais pontos dependem deste?" e medir o impacto da queda de uma subestação;
- **Interface Pygame:** mapa da rede, HUD de orçamento, cidades atendidas e eventos da tempestade.

Essas abordagens tornam o comportamento dos grafos visível e demonstram na prática os conceitos estudados na disciplina.

## 🕸️ Estruturas e Algoritmos Implementados

### 🧱 Estrutura do Grafo

Representação por **lista de adjacência**, com operações de adicionar e remover vértices e arestas. A remoção de uma aresta simula a queda de uma linha de transmissão, e a inclusão simula o reparo.

### 🌊 Busca em Largura (BFS)

Parte das usinas e visita a rede por camadas. É usada para propagar a energia, marcar quais cidades estão atendidas e calcular a distância em saltos até a fonte mais próxima, com complexidade $O(V + E)$.

### 🌲 Busca em Profundidade (DFS)

Utilizada para seguir uma cadeia de dependências até o fim, identificando todos os pontos afetados em cascata quando uma subestação cai, também em $O(V + E)$.

### 🧩 Componentes Conectados

Identifica as "ilhas" da rede depois de uma falha. Cada componente recebe um identificador e uma cor, e as cidades que ficam em um componente sem usina são marcadas como sem energia.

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
git clone <URL_DO_REPOSITORIO>
```

2. Acesse a pasta do projeto:

```bash
cd G41_Grafos_EDA2-2026.2
```

3. Instale a dependência:

```bash
pip install pygame
```

4. Execute o jogo:

```bash
python main.py
```

> Se a estrutura do projeto for dividida em mais arquivos ou pastas, o ponto de entrada continua sendo o `main.py`.

## 🎮 Como Jogar

- Clique em uma linha caída para **reparar**, gastando parte do orçamento;
- Cidades ligadas a uma usina por algum caminho ficam acesas, e as isoladas ficam apagadas;
- Selecione uma subestação para ver quem depende dela;
- A cada tempestade, novas linhas caem e o orçamento é reposto parcialmente;
- O objetivo é manter o máximo de cidades atendidas pelo maior número de rodadas.

> Os controles podem ser ajustados ao longo do desenvolvimento.

## 🧪 Funcionalidades do Sistema

- Criação e remoção de vértices e arestas do grafo;
- Propagação de energia por BFS a partir das usinas;
- Cálculo da distância em saltos até a fonte mais próxima;
- Identificação e coloração das regiões isoladas (componentes conectados);
- Análise de impacto de uma falha com DFS e grafo reverso;
- Tempestades que derrubam linhas e orçamento de reparo;
- Pontuação por cidades atendidas e rodadas sobrevividas;
- Testes dos algoritmos independentes da interface.

## 🌐 Prints do Jogo

### Tela Inicial
<p align="center">
    <img src="assets/menu.png" alt="Tela inicial do Blackout" width="600">
</p>

### Rede em Funcionamento
<p align="center">
    <img src="assets/jogo.png" alt="Partida do Blackout com a rede elétrica e o HUD" width="600">
</p>

### Propagação da Energia (BFS)
<p align="center">
    <img src="assets/bfs.png" alt="Energia se propagando camada por camada pela BFS" width="600">
</p>

### Regiões Isoladas (Componentes Conectados)
<p align="center">
    <img src="assets/ilhas.png" alt="Componentes conectados destacados após uma tempestade" width="600">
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
