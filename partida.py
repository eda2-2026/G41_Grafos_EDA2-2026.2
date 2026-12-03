import math
import random
from collections import namedtuple

from rede import CIDADE, USINA, gerar_rede

ORCAMENTO_INICIAL = 6
RECEITA_BASE = 2                # moedas por rodada, aconteca o que acontecer
CIDADES_POR_MOEDA = 2           # +1 moeda a cada N cidades com energia
INTENSIDADE_INICIAL = 2         # linhas derrubadas pela primeira tempestade
RODADAS_POR_AUMENTO = 3         # a cada N rodadas cai mais uma linha
INTENSIDADE_MAXIMA = 5
CONFIANCA_MAXIMA = 100
RECUPERACAO_CONFIANCA = 8       # ganho quando nenhuma cidade fica no escuro
PENALIDADE_MAXIMA = 45          # perda se TODA a populacao ficar no escuro
BONUS_TUDO_ACESO = 20

# o que aconteceu ao encerrar uma rodada
ResumoRodada = namedtuple(
    "ResumoRodada",
    "rodada populacao_atendida populacao_total cidades_atendidas "
    "cidades_total pontos receita variacao_confianca confianca fim",
)


def custo_reparo(rede, u, v):
    """Linhas que saem de usina custam mais; as que chegam em cidade, menos."""
    if rede.tipo(u) == USINA:
        return 3
    if rede.tipo(v) == CIDADE:
        return 1
    return 2


def intensidade(rodada):
    """Quantas linhas a tempestade da rodada derruba (cresce com o tempo)."""
    return min(INTENSIDADE_INICIAL + (rodada - 1) // RODADAS_POR_AUMENTO,
               INTENSIDADE_MAXIMA)


class Partida:
    def __init__(self, semente=None, rede=None, tempestade_inicial=True):
        self.rng = random.Random(semente)
        self.rede = rede if rede is not None else gerar_rede(self.rng)
        self.rodada = 1
        self.orcamento = ORCAMENTO_INICIAL
        self.pontos = 0
        self.confianca = CONFIANCA_MAXIMA
        self.fim = False
        self.log = []
        self.ultima_tempestade = []     # linhas derrubadas na rodada atual
        self.epicentro = None           # (x, y) normalizado da ultima tempestade
        if tempestade_inicial:
            self.tempestade()

    # ---------- consultas ----------
    def custo(self, u, v):
        return custo_reparo(self.rede, u, v)

    def pode_reparar(self, u, v):
        return (not self.fim and (u, v) in self.rede.caidas
                and self.orcamento >= self.custo(u, v))

    def _registrar(self, texto):
        self.log.append(texto)
        del self.log[:-6]

    # ---------- tempestade ----------
    def tempestade(self):
        """Derruba as linhas de pe mais proximas de um ponto sorteado do mapa.

        O ponto e a posicao de um no qualquer, entao as falhas ficam
        concentradas numa regiao, como numa tempestade de verdade.
        Devolve a lista de linhas derrubadas.
        """
        ativas = [l for l in self.rede.linhas() if self.rede.linha_ativa(*l)]
        self.ultima_tempestade = []
        if not ativas:
            return []
        centro = self.rede.no(self.rng.choice(self.rede.grafo.vertices()))
        self.epicentro = (centro.x, centro.y)

        def distancia(linha):
            a, b = self.rede.no(linha[0]), self.rede.no(linha[1])
            return math.hypot((a.x + b.x) / 2 - centro.x,
                              (a.y + b.y) / 2 - centro.y)

        ativas.sort(key=distancia)
        for u, v in ativas[:intensidade(self.rodada)]:
            self.rede.derrubar(u, v)
            self.ultima_tempestade.append((u, v))
        self._registrar(f"Tempestade! {len(self.ultima_tempestade)} linhas caíram")
        return list(self.ultima_tempestade)

    # ---------- acoes do jogador ----------
    def reparar(self, u, v):
        """Repara a linha, se ela caiu e houver orcamento. Devolve True/False."""
        if not self.pode_reparar(u, v):
            return False
        self.orcamento -= self.custo(u, v)
        self.rede.reparar(u, v)
        self._registrar(
            f"Reparo {self.rede.no(u).nome} -> {self.rede.no(v).nome} "
            f"(-{self.custo(u, v)})")
        return True

    def encerrar_rodada(self):
        """Fecha a rodada: pontua, paga a receita, atualiza a confianca e
        sorteia a proxima tempestade. Devolve um ResumoRodada (ou None se o
        jogo ja acabou)."""
        if self.fim:
            return None
        rede = self.rede
        pop_total = rede.populacao_total()
        atendidas = rede.cidades_atendidas()
        pop = sum(rede.populacao(c) for c in atendidas)
        cidades_total = len(rede.cidades())

        pontos = pop
        if len(atendidas) == cidades_total:
            pontos += BONUS_TUDO_ACESO
            variacao = min(RECUPERACAO_CONFIANCA,
                           CONFIANCA_MAXIMA - self.confianca)
        else:
            sem_energia = 1 - pop / pop_total
            variacao = -math.ceil(PENALIDADE_MAXIMA * sem_energia)
        receita = RECEITA_BASE + len(atendidas) // CIDADES_POR_MOEDA

        self.pontos += pontos
        self.orcamento += receita
        self.confianca += variacao
        resumo_rodada = self.rodada

        if self.confianca <= 0:
            self.confianca = 0
            self.fim = True
            self._registrar("A população perdeu a confiança. Fim de jogo!")
        else:
            self._registrar(f"Rodada {self.rodada}: +{pontos} pontos, "
                            f"+{receita} de orçamento")
            self.rodada += 1
            self.tempestade()

        return ResumoRodada(resumo_rodada, pop, pop_total, len(atendidas),
                            cidades_total, pontos, receita, variacao,
                            self.confianca, self.fim)