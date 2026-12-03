"""Testes do grafo. Rode com: python test_grafo.py"""
import random

from grafo import Grafo


def montar(vertices, arestas, direcionado=False):
    g = Grafo(direcionado)
    for v in vertices:
        g.adicionar_vertice(v)
    for u, v in arestas:
        g.adicionar_aresta(u, v)
    return g


def teste_vertices():
    g = Grafo()
    assert len(g) == 0
    assert g.adicionar_vertice("A", dado="usina")
    assert not g.adicionar_vertice("A")             # repetido
    assert "A" in g and "B" not in g
    assert g.dados["A"] == "usina"
    assert g.vertices() == ["A"]


def teste_aresta_nao_direcionada():
    g = montar("ABC", [("A", "B"), ("B", "C")])
    assert g.tem_aresta("A", "B") and g.tem_aresta("B", "A")
    assert g.num_arestas == 2
    assert sorted(g.vizinhos("B")) == ["A", "C"]
    assert g.arestas() == [("A", "B"), ("B", "C")]  # cada aresta uma vez


def teste_aresta_direcionada():
    g = montar("ABC", [("A", "B"), ("B", "C")], direcionado=True)
    assert g.tem_aresta("A", "B") and not g.tem_aresta("B", "A")
    assert g.vizinhos("B") == ["C"]
    assert g.grau_saida("B") == 1 and g.grau_entrada("B") == 1
    assert g.grau_entrada("A") == 0 and g.grau_saida("C") == 0


def teste_aresta_invalida():
    g = montar("AB", [("A", "B")])
    assert not g.adicionar_aresta("A", "B")         # repetida
    assert not g.adicionar_aresta("B", "A")         # repetida (nao direcionado)
    assert not g.adicionar_aresta("A", "A")         # laco
    assert not g.adicionar_aresta("A", "Z")         # vertice inexistente
    assert g.num_arestas == 1


def teste_remover_aresta():
    g = montar("ABC", [("A", "B"), ("B", "C")])
    assert g.remover_aresta("B", "A")
    assert not g.tem_aresta("A", "B") and not g.tem_aresta("B", "A")
    assert g.num_arestas == 1
    assert not g.remover_aresta("A", "B")           # ja removida
    d = montar("AB", [("A", "B")], direcionado=True)
    assert not d.remover_aresta("B", "A")           # so existe A -> B
    assert d.remover_aresta("A", "B") and d.num_arestas == 0


def teste_remover_vertice_nao_direcionado():
    g = montar("ABCD", [("A", "B"), ("A", "C"), ("A", "D"), ("C", "D")])
    assert g.remover_vertice("A")
    assert "A" not in g and len(g) == 3
    assert g.num_arestas == 1
    assert g.vizinhos("B") == [] and g.vizinhos("C") == ["D"]
    assert not g.remover_vertice("A")


def teste_remover_vertice_direcionado():
    g = montar("ABC", [("A", "B"), ("B", "C"), ("C", "A"), ("B", "A")],
               direcionado=True)
    assert g.num_arestas == 4
    assert g.remover_vertice("B")                   # tira A->B, B->C e B->A
    assert g.num_arestas == 1
    assert g.arestas() == [("C", "A")]


def teste_readicionar_vertice_removido():
    g = montar("AB", [("A", "B")])
    g.remover_vertice("A")
    assert g.adicionar_vertice("A")
    assert g.vizinhos("A") == [] and g.vizinhos("B") == []
    assert g.adicionar_aresta("A", "B") and g.num_arestas == 1


def teste_grau_inexistente_levanta_erro():
    g = Grafo(direcionado=True)
    try:
        g.grau_entrada("X")
    except KeyError:
        return
    raise AssertionError("era esperado KeyError")


def teste_copia_e_independente():
    g = montar("ABC", [("A", "B"), ("B", "C")])
    g.dados["A"] = "usina"
    c = g.copia()
    assert c.vertices() == g.vertices() and c.arestas() == g.arestas()
    assert c.dados["A"] == "usina"
    c.remover_aresta("A", "B")
    c.adicionar_vertice("Z")
    assert g.tem_aresta("A", "B") and "Z" not in g


def teste_aleatorio_contra_modelo():
    for direcionado in (False, True):
        rng = random.Random(3)
        g = Grafo(direcionado)
        vs, arestas = set(), set()

        def chave(u, v):
            return (u, v) if direcionado else frozenset((u, v))

        for _ in range(2000):
            op = rng.random()
            if op < 0.25:
                v = rng.randint(0, 14)
                assert g.adicionar_vertice(v) == (v not in vs)
                vs.add(v)
            elif op < 0.33 and vs:
                v = rng.choice(sorted(vs))
                assert g.remover_vertice(v)
                vs.remove(v)
                arestas = {e for e in arestas if v not in e}
            elif op < 0.70:
                u, v = rng.randint(0, 14), rng.randint(0, 14)
                esperado = (u in vs and v in vs and u != v
                            and chave(u, v) not in arestas)
                assert g.adicionar_aresta(u, v) == esperado
                if esperado:
                    arestas.add(chave(u, v))
            else:
                u, v = rng.randint(0, 14), rng.randint(0, 14)
                esperado = chave(u, v) in arestas
                assert g.remover_aresta(u, v) == esperado
                arestas.discard(chave(u, v))

            assert sorted(g.vertices()) == sorted(vs)
            assert g.num_arestas == len(arestas)
            listadas = g.arestas()
            assert len(listadas) == len(arestas)
            if direcionado:
                assert set(listadas) == arestas
            else:
                assert {frozenset(e) for e in listadas} == arestas
            for v in vs:
                if direcionado:
                    saida = {b for a, b in arestas if a == v}
                    entrada = {a for a, b in arestas if b == v}
                else:
                    saida = entrada = {x for e in arestas if v in e
                                       for x in e if x != v}
                assert sorted(g.vizinhos(v)) == sorted(saida)
                assert g.grau_saida(v) == len(saida)
                assert g.grau_entrada(v) == len(entrada)


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("teste_")]
    for t in testes:
        t()
        print(f"ok  {t.__name__}")
    print(f"\n{len(testes)} testes passaram")