from collections import namedtuple

from estruturas import Fila, Pilha

# ordem: vertices na ordem em que foram visitados
# dist:  vertice -> saltos ate a origem mais proxima
# pai:   vertice -> de quem ele foi descoberto (None para as origens)
ResultadoBFS = namedtuple("ResultadoBFS", "ordem dist pai")

# entrada/saida: "tempos" de descoberta e de termino de cada vertice
ResultadoDFS = namedtuple("ResultadoDFS", "ordem pai entrada saida")


def bfs(g, origens):
    """BFS com varias origens ao mesmo tempo (todas com distancia 0).

    `origens` e uma lista de vertices. Origens que nao existem no grafo
    sao ignoradas.
    """
    dist, pai, ordem = {}, {}, []
    fila = Fila()
    for o in origens:
        if o in g and o not in dist:
            dist[o] = 0
            pai[o] = None
            fila.enfileirar(o)

    while not fila.vazia():
        v = fila.desenfileirar()
        ordem.append(v)
        for w in g.adj[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                pai[w] = v
                fila.enfileirar(w)
    return ResultadoBFS(ordem, dist, pai)


def camadas(resultado):
    """Agrupa a ordem da BFS por distancia: [[origens], [1 salto], [2 saltos]...].

    Usado para animar a energia se espalhando camada por camada.
    """
    lista = []
    for v in resultado.ordem:
        d = resultado.dist[v]
        while len(lista) <= d:
            lista.append([])
        lista[d].append(v)
    return lista


def dfs(g, origem):
    """DFS iterativa a partir de `origem`, com uma Pilha explicita.

    Cada quadro da pilha guarda [vertice, indice do proximo vizinho, vizinhos],
    o que reproduz exatamente a ordem da versao recursiva sem estourar o
    limite de recursao do Python.
    """
    pai, entrada, saida, ordem = {}, {}, {}, []
    if origem not in g:
        return ResultadoDFS(ordem, pai, entrada, saida)

    tempo = 0
    pai[origem] = None
    entrada[origem] = tempo
    tempo += 1
    ordem.append(origem)
    pilha = Pilha()
    pilha.empilhar([origem, 0, g.vizinhos(origem)])

    while not pilha.vazia():
        quadro = pilha.topo()
        v, i, viz = quadro
        if i < len(viz):
            quadro[1] += 1
            w = viz[i]
            if w not in pai:
                pai[w] = v
                entrada[w] = tempo
                tempo += 1
                ordem.append(w)
                pilha.empilhar([w, 0, g.vizinhos(w)])
        else:
            saida[v] = tempo
            tempo += 1
            pilha.desempilhar()
    return ResultadoDFS(ordem, pai, entrada, saida)


def caminho(pai, destino):
    """Reconstroi o caminho origem -> destino a partir do mapa `pai`.

    Devolve None se o destino nao foi alcancado.
    """
    if destino not in pai:
        return None
    rota = []
    v = destino
    while v is not None:
        rota.append(v)
        v = pai[v]
    rota.reverse()
    return rota