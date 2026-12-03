import random

from buscas import bfs
from componentes import componentes_conectados, grafo_reverso, rotular_componentes
from grafo import Grafo


def montar(vertices, arestas, direcionado=False):
    g = Grafo(direcionado)
    for v in vertices:
        g.adicionar_vertice(v)
    for u, v in arestas:
        g.adicionar_aresta(u, v)
    return g


def normalizar(componentes):
    return sorted(sorted(c) for c in componentes)


def teste_componentes_do_exemplo():
    g = montar(["U", "S1", "S2", "C1", "C2", "C3", "C4", "C5"],
               [("U", "S1"), ("U", "S2"), ("S1", "C1"), ("S2", "C2"), ("C3", "C4")])
    assert normalizar(componentes_conectados(g)) == [
        ["C1", "C2", "S1", "S2", "U"], ["C3", "C4"], ["C5"]]


def teste_grafo_vazio_e_vertices_isolados():
    assert componentes_conectados(Grafo()) == []
    g = montar("ABC", [])
    assert normalizar(componentes_conectados(g)) == [["A"], ["B"], ["C"]]


def teste_ordem_dos_componentes_segue_o_primeiro_vertice():
    g = montar("ABCD", [("A", "C"), ("B", "D")])
    assert [c[0] for c in componentes_conectados(g)] == ["A", "B"]


def teste_cortar_aresta_separa_ilhas():
    g = montar("ABCDE", [("A", "B"), ("B", "C"), ("C", "D"), ("D", "E")])
    assert len(componentes_conectados(g)) == 1
    g.remover_aresta("C", "D")                       # tempestade derruba a linha
    assert normalizar(componentes_conectados(g)) == [["A", "B", "C"], ["D", "E"]]
    g.adicionar_aresta("C", "D")                     # reparo
    assert len(componentes_conectados(g)) == 1


def teste_direcionado_ignora_o_sentido():
    g = montar("ABC", [("A", "B"), ("C", "B")], direcionado=True)
    assert normalizar(componentes_conectados(g)) == [["A", "B", "C"]]


def teste_rotulos():
    g = montar("ABCD", [("A", "B"), ("C", "D")])
    r = rotular_componentes(g)
    assert r["A"] == r["B"] == 0 and r["C"] == r["D"] == 1


def teste_reverso_inverte_as_arestas():
    g = montar("ABC", [("A", "B"), ("B", "C")], direcionado=True)
    g.dados["A"] = "usina"
    r = grafo_reverso(g)
    assert r.direcionado
    assert sorted(r.arestas()) == [("B", "A"), ("C", "B")]
    assert r.dados["A"] == "usina"
    assert g.arestas() == [("A", "B"), ("B", "C")]    # original intacto


def teste_reverso_mostra_quem_alimenta():
    # U -> S1 -> C1 e U -> S2 -> C2
    g = montar(["U", "S1", "S2", "C1", "C2"],
               [("U", "S1"), ("S1", "C1"), ("U", "S2"), ("S2", "C2")],
               direcionado=True)
    r = grafo_reverso(g)
    assert set(bfs(r, ["C1"]).dist) == {"C1", "S1", "U"}    # quem alimenta C1
    assert set(bfs(g, ["S1"]).dist) == {"S1", "C1"}         # quem depende de S1


def teste_reverso_do_reverso_e_o_original():
    rng = random.Random(5)
    for _ in range(100):
        n = rng.randint(1, 15)
        g = Grafo(direcionado=True)
        for v in range(n):
            g.adicionar_vertice(v)
        for _ in range(rng.randint(0, 30)):
            g.adicionar_aresta(rng.randrange(n), rng.randrange(n))
        r = grafo_reverso(g)
        assert r.num_arestas == g.num_arestas
        assert set(grafo_reverso(r).arestas()) == set(g.arestas())
        assert set(r.arestas()) == {(v, u) for u, v in g.arestas()}


def teste_reverso_nao_direcionado_e_copia():
    g = montar("ABC", [("A", "B")])
    r = grafo_reverso(g)
    assert not r.direcionado and r is not g
    assert r.arestas() == g.arestas()


def teste_aleatorio_componentes_contra_union_find():
    rng = random.Random(21)
    for _ in range(300):
        n = rng.randint(1, 25)
        direcionado = rng.random() < 0.5
        g = Grafo(direcionado)
        for v in range(n):
            g.adicionar_vertice(v)
        for _ in range(rng.randint(0, 30)):
            g.adicionar_aresta(rng.randrange(n), rng.randrange(n))

        raiz = list(range(n))                        # oraculo: union-find

        def achar(x):
            while raiz[x] != x:
                raiz[x] = raiz[raiz[x]]
                x = raiz[x]
            return x

        for u, v in g.arestas():
            raiz[achar(u)] = achar(v)
        grupos = {}
        for v in range(n):
            grupos.setdefault(achar(v), []).append(v)

        assert normalizar(componentes_conectados(g)) == normalizar(grupos.values())


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("teste_")]
    for t in testes:
        t()
        print(f"ok  {t.__name__}")
    print(f"\n{len(testes)} testes passaram")