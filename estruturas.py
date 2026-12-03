"""Estruturas auxiliares feitas a mao: Fila e Pilha.

A Fila e usada pela busca em largura (BFS) e pelos componentes conectados;
a Pilha e usada pela busca em profundidade (DFS) iterativa.
"""


class Fila:
    """Fila FIFO. Guarda um indice de inicio para nao deslocar a lista a cada
    remocao, e compacta de tempos em tempos para nao crescer sem limite."""

    def __init__(self):
        self._itens = []
        self._inicio = 0

    def enfileirar(self, item):
        self._itens.append(item)

    def desenfileirar(self):
        if self.vazia():
            raise IndexError("fila vazia")
        item = self._itens[self._inicio]
        self._itens[self._inicio] = None        # solta a referencia
        self._inicio += 1
        if self._inicio > 32 and self._inicio * 2 > len(self._itens):
            self._itens = self._itens[self._inicio:]
            self._inicio = 0
        return item

    def frente(self):
        if self.vazia():
            raise IndexError("fila vazia")
        return self._itens[self._inicio]

    def vazia(self):
        return self._inicio >= len(self._itens)

    def __len__(self):
        return len(self._itens) - self._inicio


class Pilha:
    """Pilha LIFO."""

    def __init__(self):
        self._itens = []

    def empilhar(self, item):
        self._itens.append(item)

    def desempilhar(self):
        if self.vazia():
            raise IndexError("pilha vazia")
        return self._itens.pop()

    def topo(self):
        if self.vazia():
            raise IndexError("pilha vazia")
        return self._itens[-1]

    def vazia(self):
        return not self._itens

    def __len__(self):
        return len(self._itens)