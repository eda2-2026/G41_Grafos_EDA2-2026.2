"""Testes de Fila e Pilha. Rode com: python test_estruturas.py"""
import random

from estruturas import Fila, Pilha


def erro(tipo, funcao):
    try:
        funcao()
    except tipo:
        return True
    return False


def teste_fila_ordem_fifo():
    f = Fila()
    assert f.vazia() and len(f) == 0
    for x in [1, 2, 3]:
        f.enfileirar(x)
    assert len(f) == 3 and f.frente() == 1
    assert [f.desenfileirar() for _ in range(3)] == [1, 2, 3]
    assert f.vazia()


def teste_fila_vazia_levanta_erro():
    f = Fila()
    assert erro(IndexError, f.desenfileirar)
    assert erro(IndexError, f.frente)


def teste_fila_intercalando_operacoes():
    f = Fila()
    f.enfileirar("a")
    f.enfileirar("b")
    assert f.desenfileirar() == "a"
    f.enfileirar("c")
    assert f.desenfileirar() == "b"
    assert f.desenfileirar() == "c"
    assert f.vazia()


def teste_fila_compacta_sem_perder_itens():
    rng = random.Random(1)
    f = Fila()
    esperado = []
    proximo = 0
    for _ in range(5000):
        if esperado and rng.random() < 0.5:
            assert f.desenfileirar() == esperado.pop(0)
        else:
            f.enfileirar(proximo)
            esperado.append(proximo)
            proximo += 1
        assert len(f) == len(esperado)
    while esperado:
        assert f.desenfileirar() == esperado.pop(0)
    assert f.vazia()


def teste_pilha_ordem_lifo():
    p = Pilha()
    assert p.vazia()
    for x in [1, 2, 3]:
        p.empilhar(x)
    assert len(p) == 3 and p.topo() == 3
    assert [p.desempilhar() for _ in range(3)] == [3, 2, 1]
    assert p.vazia()


def teste_pilha_vazia_levanta_erro():
    p = Pilha()
    assert erro(IndexError, p.desempilhar)
    assert erro(IndexError, p.topo)


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("teste_")]
    for t in testes:
        t()
        print(f"ok  {t.__name__}")
    print(f"\n{len(testes)} testes passaram")