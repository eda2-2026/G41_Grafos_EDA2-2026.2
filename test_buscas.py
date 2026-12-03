"""Testes de BFS e DFS. Rode com: python test_buscas.py"""
import random

from buscas import bfs, camadas, caminho, dfs
from grafo import Grafo


def montar(vertices, arestas, direcionado=False):
    g = Grafo(direcionado)
    for v in vertices:
        g.adicionar_vertice(v)
    for u, v in arestas:
        g.adicionar_aresta(u, v)
    return g


# Grafo de exemplo (nao direcionado):
#
#   U --- S1 --- C1
#   |      |
#   S2 --- C2     C3 --- C4   (C3 e C4 nao tem ligacao com a usina)
EXEMPLO_V = ["U", "S1", "S2", "C1", "C2", "C3", "C4"]
EXEMPLO_A = [("U", "S1"), ("U", "S2"), ("S1", "C1"), ("S1", "C2"),
             ("S2", "C2"), ("C3", "C4")]


def teste_bfs_distancias():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = bfs(g, ["U"])
    assert r.dist == {"U": 0, "S1": 1, "S2": 1, "C1": 2, "C2": 2}
    assert "C3" not in r.dist and "C4" not in r.dist      # sem energia
    assert r.ordem[0] == "U" and len(r.ordem) == 5


def teste_bfs_ordem_por_camadas():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = bfs(g, ["U"])
    assert camadas(r) == [["U"], ["S1", "S2"], ["C1", "C2"]]
    # nunca visita um vertice mais distante antes de um mais proximo
    dists = [r.dist[v] for v in r.ordem]
    assert dists == sorted(dists)


def teste_bfs_varias_origens():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = bfs(g, ["U", "C3"])
    assert r.dist["C3"] == 0 and r.dist["C4"] == 1
    assert r.dist["C2"] == 2
    assert set(r.dist) == set(EXEMPLO_V)


def teste_bfs_ignora_origem_inexistente_e_repetida():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    assert bfs(g, ["Z"]).ordem == []
    assert bfs(g, []).ordem == []
    r = bfs(g, ["U", "U", "Z"])
    assert r.ordem.count("U") == 1 and len(r.ordem) == 5


def teste_bfs_respeita_direcao():
    g = montar("ABC", [("A", "B"), ("C", "B")], direcionado=True)
    assert set(bfs(g, ["A"]).dist) == {"A", "B"}     # nao chega em C
    assert set(bfs(g, ["C"]).dist) == {"C", "B"}


def teste_caminho_minimo_em_saltos():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = bfs(g, ["U"])
    rota = caminho(r.pai, "C2")
    assert rota is not None
    assert rota[0] == "U" and rota[-1] == "C2" and len(rota) == r.dist["C2"] + 1
    for a, b in zip(rota, rota[1:]):
        assert g.tem_aresta(a, b)
    assert caminho(r.pai, "U") == ["U"]
    assert caminho(r.pai, "C3") is None


def teste_dfs_ordem_e_alcance():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = dfs(g, "U")
    assert r.ordem == ["U", "S1", "C1", "C2", "S2"]
    assert set(r.ordem) == {"U", "S1", "S2", "C1", "C2"}
    assert r.pai["C2"] == "S1" and r.pai["U"] is None


def teste_dfs_tempos_formam_parenteses():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = dfs(g, "U")
    for v in r.ordem:
        assert r.entrada[v] < r.saida[v]
    for v in r.ordem:                     # filho fica "dentro" do intervalo do pai
        p = r.pai[v]
        if p is not None:
            assert r.entrada[p] < r.entrada[v] < r.saida[v] < r.saida[p]


def teste_dfs_origem_inexistente():
    g = montar(EXEMPLO_V, EXEMPLO_A)
    r = dfs(g, "Z")
    assert r.ordem == [] and r.pai == {}


def teste_dfs_cadeia_longa_nao_estoura_recursao():
    n = 5000                              # bem acima do limite de recursao (1000)
    g = montar(range(n), [(i, i + 1) for i in range(n - 1)])
    r = dfs(g, 0)
    assert len(r.ordem) == n and r.ordem[-1] == n - 1


def teste_dfs_direcionado_mostra_dependentes():
    # U alimenta S1, que alimenta C1 e C2; S2 e independente
    g = montar(["U", "S1", "S2", "C1", "C2"],
               [("U", "S1"), ("S1", "C1"), ("S1", "C2"), ("U", "S2")],
               direcionado=True)
    assert set(dfs(g, "S1").ordem) == {"S1", "C1", "C2"}


def grafo_aleatorio(rng, direcionado):
    n = rng.randint(1, 25)
    g = Grafo(direcionado)
    for v in range(n):
        g.adicionar_vertice(v)
    for _ in range(rng.randint(0, 40)):
        g.adicionar_aresta(rng.randrange(n), rng.randrange(n))
    return g


def distancias_por_relaxamento(g, origens):
    """Oraculo independente: relaxa todas as arestas ate nada mudar."""
    inf = float("inf")
    d = {v: inf for v in g.vertices()}
    for o in origens:
        d[o] = 0
    pares = list(g.arestas())
    if not g.direcionado:
        pares += [(v, u) for u, v in pares]
    mudou = True
    while mudou:
        mudou = False
        for u, v in pares:
            if d[u] + 1 < d[v]:
                d[v] = d[u] + 1
                mudou = True
    return {v: x for v, x in d.items() if x != inf}


def teste_aleatorio_bfs_igual_ao_oraculo():
    rng = random.Random(11)
    for _ in range(300):
        g = grafo_aleatorio(rng, direcionado=rng.random() < 0.5)
        origens = rng.sample(g.vertices(), rng.randint(1, min(3, len(g))))
        assert bfs(g, origens).dist == distancias_por_relaxamento(g, origens)


def teste_aleatorio_dfs_alcanca_o_mesmo_que_bfs():
    rng = random.Random(12)
    for _ in range(300):
        g = grafo_aleatorio(rng, direcionado=rng.random() < 0.5)
        origem = rng.choice(g.vertices())
        a = dfs(g, origem)
        assert set(a.ordem) == set(bfs(g, [origem]).dist)
        assert len(a.ordem) == len(set(a.ordem))          # sem repeticao
        assert set(a.entrada) == set(a.saida) == set(a.ordem)


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("teste_")]
    for t in testes:
        t()
        print(f"ok  {t.__name__}")
    print(f"\n{len(testes)} testes passaram")