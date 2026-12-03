from collections import namedtuple

from buscas import bfs, dfs
from componentes import componentes_conectados, grafo_reverso
from grafo import Grafo

USINA = "usina"
SUBESTACAO = "subestacao"
CIDADE = "cidade"

# x e y entre 0 e 1 (a interface converte para pixels); populacao em milhares
NoRede = namedtuple("NoRede", "tipo nome x y populacao")

# vertices: ids dos nos da regiao; cidades: quantas cidades; populacao: soma
Regiao = namedtuple("Regiao", "vertices cidades populacao")

NOMES_CIDADES = [
    "Aurora", "Bela Vista", "Campo Verde", "Dois Rios", "Esperança",
    "Floresta", "Granito", "Horizonte", "Ipê Alto", "Monte Claro",
    "Nova Aliança", "Pedra Azul", "Rio Dourado", "Serra Branca", "Vale Verde",
    "Boa Sorte",
]
NOMES_USINAS = ["Usina Hidrelétrica", "Usina Solar", "Usina Eólica",
                "Usina Térmica"]


class Rede:
    def __init__(self, grafo):
        self.grafo = grafo                  # so as linhas que estao de pe
        self.caidas = set()                 # linhas derrubadas: {(u, v)}
        self._linhas = grafo.arestas()      # todas as linhas do projeto

    @classmethod
    def a_partir_de(cls, nos, linhas):
        """Monta a rede a partir de {id: NoRede} e de uma lista de (u, v)."""
        g = Grafo(direcionado=True)
        for v, no in nos.items():
            g.adicionar_vertice(v, no)
        for u, v in linhas:
            g.adicionar_aresta(u, v)
        return cls(g)

    # ---------- dados dos nos ----------
    def no(self, v):
        return self.grafo.dados[v]

    def tipo(self, v):
        return self.grafo.dados[v].tipo

    def populacao(self, v):
        return self.grafo.dados[v].populacao

    def usinas(self):
        return [v for v in self.grafo.vertices() if self.tipo(v) == USINA]

    def cidades(self):
        return [v for v in self.grafo.vertices() if self.tipo(v) == CIDADE]

    def populacao_total(self):
        return sum(self.populacao(c) for c in self.cidades())

    # ---------- linhas ----------
    def linhas(self):
        """Todas as linhas do projeto, de pe ou caidas."""
        return list(self._linhas)

    def linha_ativa(self, u, v):
        return self.grafo.tem_aresta(u, v)

    def linhas_caidas(self):
        return [l for l in self._linhas if l in self.caidas]

    def derrubar(self, u, v):
        """Tempestade derruba a linha. False se ela nao esta de pe."""
        if not self.grafo.remover_aresta(u, v):
            return False
        self.caidas.add((u, v))
        return True

    def reparar(self, u, v):
        """Religa a linha. False se ela nao estava caida."""
        if (u, v) not in self.caidas:
            return False
        self.grafo.adicionar_aresta(u, v)
        self.caidas.discard((u, v))
        return True

    # ---------- energia (BFS) ----------
    def energia(self):
        """BFS multi-origem a partir de todas as usinas.

        Devolve o ResultadoBFS: `dist` tem so os nos que recebem energia e,
        para cada um, quantos saltos o separam da usina mais proxima.
        """
        return bfs(self.grafo, self.usinas())

    def _populacao_atendida_em(self, dist):
        return sum(self.populacao(c) for c in self.cidades() if c in dist)

    def populacao_atendida(self):
        return self._populacao_atendida_em(self.energia().dist)

    def cidades_atendidas(self):
        dist = self.energia().dist
        return [c for c in self.cidades() if c in dist]

    # ---------- regioes apagadas (componentes conectados) ----------
    def regioes_apagadas(self):
        """Ilhas de nos sem energia, uma Regiao por componente conectado.

        Monta o subgrafo so com os nos apagados (e as linhas entre eles) e
        procura seus componentes conectados. Duas cidades no escuro ligadas
        entre si ficam na mesma regiao; cidades apagadas sem ligacao entre
        elas ficam em regioes separadas. Uma regiao pode ter so subestacoes.
        """
        dist = self.energia().dist
        apagados = [v for v in self.grafo.vertices() if v not in dist]
        escuro = set(apagados)

        sub = Grafo(direcionado=True)
        for v in apagados:
            sub.adicionar_vertice(v)
        for u, v in self.grafo.arestas():
            if u in escuro and v in escuro:
                sub.adicionar_aresta(u, v)

        regioes = []
        for comp in componentes_conectados(sub):
            cidades = [v for v in comp if self.tipo(v) == CIDADE]
            regioes.append(Regiao(comp, len(cidades),
                                  sum(self.populacao(c) for c in cidades)))
        return regioes

    # ---------- impacto (DFS e grafo reverso) ----------
    def dependentes(self, v):
        """Nos a jusante de v: tudo que a DFS alcanca seguindo as linhas."""
        return dfs(self.grafo, v).ordem[1:]

    def fornecedores(self, v):
        """Nos a montante de v: quem pode alimenta-lo (BFS no grafo reverso)."""
        return bfs(grafo_reverso(self.grafo), [v]).ordem[1:]

    def usinas_ligadas(self, v):
        """Usinas que, pelas linhas de pe, conseguem chegar ate v."""
        return [u for u in self.fornecedores(v) if self.tipo(u) == USINA]

    def perda_se_cair(self, v):
        """Populacao que ficaria sem energia se o no v saisse do ar."""
        base = self.populacao_atendida()
        g = self.grafo.copia()
        g.remover_vertice(v)
        dist = bfs(g, [u for u in self.usinas() if u != v]).dist
        atendida = sum(self.populacao(c) for c in self.cidades()
                       if c in dist)
        return base - atendida

    def pontos_criticos(self):
        """Usinas e subestacoes cuja queda apagaria alguem, da maior perda
        para a menor: [(no, populacao_perdida)]."""
        lista = []
        for v in self.grafo.vertices():
            if self.tipo(v) != CIDADE:
                perda = self.perda_se_cair(v)
                if perda > 0:
                    lista.append((v, perda))
        lista.sort(key=lambda item: -item[1])
        return lista

    def ganho_reparo(self, u, v):
        """Populacao que volta a ter energia se a linha (u, v) for reparada."""
        if (u, v) not in self.caidas:
            return 0
        g = self.grafo.copia()
        g.adicionar_aresta(u, v)
        dist = bfs(g, self.usinas()).dist
        return self._populacao_atendida_em(dist) - self.populacao_atendida()


# ---------------------------------------------------------------------------
# Geracao do mapa
# ---------------------------------------------------------------------------
def gerar_rede(rng, tamanhos=(2, 3, 4, 6)):
    """Gera uma rede em camadas: usinas -> subestacoes -> ... -> cidades.

    `tamanhos` e a quantidade de nos em cada camada. As linhas ligam camadas
    vizinhas, preferindo nos proximos na vertical. Toda subestacao e cidade
    recebe energia de alguem e toda usina e subestacao alimenta alguem, e
    parte das ligacoes e redundante (dois caminhos), o que faz o reparo ser
    uma decisao e nao uma obrigacao.
    """
    n_camadas = len(tamanhos)
    cidades = rng.sample(NOMES_CIDADES, tamanhos[-1])
    usinas = rng.sample(NOMES_USINAS, tamanhos[0])

    nos = {}
    camadas = []
    n_sub = 0
    for i, quantidade in enumerate(tamanhos):
        x_base = 0.05 + 0.90 * i / (n_camadas - 1)
        ids = []
        for k in range(quantidade):
            y = (k + 0.5) / quantidade + rng.uniform(-0.2, 0.2) / quantidade
            x = x_base + rng.uniform(-0.025, 0.025)
            if i == 0:
                v = f"U{k + 1}"
                no = NoRede(USINA, usinas[k], x, y, 0)
            elif i == n_camadas - 1:
                v = f"C{k + 1}"
                no = NoRede(CIDADE, cidades[k], x, y, rng.randint(2, 12) * 5)
            else:
                n_sub += 1
                v = f"S{n_sub}"
                no = NoRede(SUBESTACAO, f"Sub. {chr(64 + n_sub)}", x, y, 0)
            nos[v] = no
            ids.append(v)
        camadas.append(ids)

    linhas = []
    for i in range(n_camadas - 1):
        origem, destino = camadas[i], camadas[i + 1]
        escolhidas = set()
        for d in destino:
            por_distancia = sorted(origem, key=lambda o: abs(nos[o].y - nos[d].y))
            escolhidas.add((por_distancia[0], d))              # fornecedor principal
            if len(por_distancia) > 1 and rng.random() < 0.55:
                escolhidas.add((por_distancia[1], d))          # reserva
        for o in origem:
            if not any(a == o for a, _ in escolhidas):         # ninguem sem saida
                d = min(destino, key=lambda d: abs(nos[d].y - nos[o].y))
                escolhidas.add((o, d))
        linhas.extend(sorted(escolhidas))

    return Rede.a_partir_de(nos, linhas)