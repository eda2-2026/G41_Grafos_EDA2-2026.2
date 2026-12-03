from estruturas import Fila
from grafo import Grafo


def _visao_nao_direcionada(g):
    """Vizinhos de cada vertice ignorando o sentido das arestas."""
    viz = {v: list(g.adj[v]) for v in g.adj}
    if g.direcionado:
        for u in g.adj:
            for w in g.adj[u]:
                viz[w].append(u)
    return viz


def componentes_conectados(g):
    """Lista de componentes; cada componente e uma lista de vertices.

    Em grafo direcionado o sentido das arestas e ignorado (componentes
    fracamente conectados). Os componentes saem na ordem do primeiro vertice
    de cada um no grafo.
    """
    viz = _visao_nao_direcionada(g)
    visto = set()
    componentes = []
    for inicio in g.vertices():
        if inicio in visto:
            continue
        visto.add(inicio)
        componente = []
        fila = Fila()
        fila.enfileirar(inicio)
        while not fila.vazia():
            v = fila.desenfileirar()
            componente.append(v)
            for w in viz[v]:
                if w not in visto:
                    visto.add(w)
                    fila.enfileirar(w)
        componentes.append(componente)
    return componentes


def rotular_componentes(g):
    """Dicionario vertice -> numero do componente (0, 1, 2...)."""
    rotulos = {}
    for numero, componente in enumerate(componentes_conectados(g)):
        for v in componente:
            rotulos[v] = numero
    return rotulos


def grafo_reverso(g):
    """Novo grafo com todas as arestas invertidas (u -> v vira v -> u).

    Em grafo nao direcionado o reverso e igual ao original; devolve uma copia.
    """
    if not g.direcionado:
        return g.copia()
    r = Grafo(direcionado=True)
    for v in g.vertices():
        r.adicionar_vertice(v, g.dados[v])
    for u, v in g.arestas():
        r.adicionar_aresta(v, u)
    return r