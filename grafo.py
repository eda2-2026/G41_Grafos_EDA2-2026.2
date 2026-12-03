class Grafo:
    def __init__(self, direcionado=False):
        self.direcionado = direcionado
        self.adj = {}            # vertice -> lista de vizinhos
        self.dados = {}          # vertice -> dado opcional
        self._ordem = {}         # vertice -> ordem de insercao
        self._proximo = 0
        self._num_arestas = 0

    # ---------- consultas ----------
    def __len__(self):
        return len(self.adj)

    def __contains__(self, v):
        return v in self.adj

    @property
    def num_arestas(self):
        return self._num_arestas

    def tem_vertice(self, v):
        return v in self.adj

    def tem_aresta(self, u, v):
        return u in self.adj and v in self.adj[u]

    def vertices(self):
        return list(self.adj)

    def vizinhos(self, v):
        """Lista (copia) dos vizinhos de v; no direcionado, so os de saida."""
        return list(self.adj[v])

    def arestas(self):
        """Lista de pares (u, v). No nao direcionado cada aresta aparece uma vez."""
        resultado = []
        for u in self.adj:
            for v in self.adj[u]:
                if self.direcionado or self._ordem[u] < self._ordem[v]:
                    resultado.append((u, v))
        return resultado

    def grau_saida(self, v):
        return len(self.adj[v])

    def grau_entrada(self, v):
        if v not in self.adj:
            raise KeyError(v)
        if not self.direcionado:
            return len(self.adj[v])
        return sum(1 for u in self.adj if v in self.adj[u])

    # ---------- vertices ----------
    def adicionar_vertice(self, v, dado=None):
        """Adiciona o vertice. Retorna False se ele ja existir."""
        if v in self.adj:
            return False
        self.adj[v] = []
        self.dados[v] = dado
        self._ordem[v] = self._proximo
        self._proximo += 1
        return True

    def remover_vertice(self, v):
        """Remove o vertice e todas as arestas ligadas a ele."""
        if v not in self.adj:
            return False
        if self.direcionado:
            self._num_arestas -= len(self.adj[v])        # arestas v -> w
            for u in self.adj:                           # arestas u -> v
                if v in self.adj[u]:
                    self.adj[u].remove(v)
                    self._num_arestas -= 1
        else:
            for w in self.adj[v]:
                self.adj[w].remove(v)
            self._num_arestas -= len(self.adj[v])
        del self.adj[v]
        del self.dados[v]
        del self._ordem[v]
        return True

    # ---------- arestas ----------
    def adicionar_aresta(self, u, v):
        """Adiciona a aresta u-v (ou u->v). Retorna False se nao for possivel:
        vertice inexistente, laco ou aresta ja existente."""
        if u not in self.adj or v not in self.adj or u == v:
            return False
        if v in self.adj[u]:
            return False
        self.adj[u].append(v)
        if not self.direcionado:
            self.adj[v].append(u)
        self._num_arestas += 1
        return True

    def remover_aresta(self, u, v):
        """Remove a aresta. Retorna False se ela nao existir."""
        if not self.tem_aresta(u, v):
            return False
        self.adj[u].remove(v)
        if not self.direcionado:
            self.adj[v].remove(u)
        self._num_arestas -= 1
        return True

    # ---------- copia ----------
    def copia(self):
        novo = Grafo(self.direcionado)
        for v in self.adj:
            novo.adicionar_vertice(v, self.dados[v])
        for u, v in self.arestas():
            novo.adicionar_aresta(u, v)
        return novo