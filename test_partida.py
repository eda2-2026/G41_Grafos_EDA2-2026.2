"""Testes das regras do jogo. Rode com: python test_partida.py"""
import math
import random

from partida import (BONUS_TUDO_ACESO, CONFIANCA_MAXIMA, INTENSIDADE_MAXIMA,
                     ORCAMENTO_INICIAL, PENALIDADE_MAXIMA, RECEITA_BASE,
                     RECUPERACAO_CONFIANCA, Partida, custo_reparo, intensidade)
from rede import CIDADE, SUBESTACAO, USINA, NoRede, Rede
from test_rede import rede_exemplo


def nova(rede=None, semente=1):
    """Partida sem a tempestade inicial, para os testes controlarem tudo."""
    return Partida(semente=semente, rede=rede or rede_exemplo(),
                   tempestade_inicial=False)


# ---------- economia ----------
def teste_custo_por_tipo_de_linha():
    nos = {
        "U": NoRede(USINA, "U", 0.0, 0.5, 0),
        "S1": NoRede(SUBESTACAO, "A", 0.3, 0.5, 0),
        "S2": NoRede(SUBESTACAO, "B", 0.6, 0.5, 0),
        "C": NoRede(CIDADE, "C", 0.9, 0.5, 10),
    }
    r = Rede.a_partir_de(nos, [("U", "S1"), ("S1", "S2"), ("S2", "C")])
    assert custo_reparo(r, "U", "S1") == 3      # sai de usina
    assert custo_reparo(r, "S1", "S2") == 2     # entre subestacoes
    assert custo_reparo(r, "S2", "C") == 1      # chega em cidade


def teste_intensidade_cresce_e_tem_teto():
    valores = [intensidade(r) for r in range(1, 60)]
    assert valores == sorted(valores)
    assert valores[0] < valores[-1] == INTENSIDADE_MAXIMA


# ---------- tempestade ----------
def teste_partida_normal_comeca_com_tempestade():
    p = Partida(semente=1)
    assert len(p.ultima_tempestade) == intensidade(1)
    assert set(p.ultima_tempestade) == p.rede.caidas
    assert p.epicentro is not None
    assert p.rede.populacao_atendida() <= p.rede.populacao_total()


def teste_tempestade_derruba_as_linhas_mais_proximas_do_epicentro():
    for semente in range(30):
        p = nova(semente=semente)
        derrubadas = p.tempestade()
        assert len(derrubadas) == intensidade(1)
        assert set(derrubadas) == p.rede.caidas
        assert p.epicentro is not None

        ex, ey = p.epicentro

        def distancia(linha):
            a, b = p.rede.no(linha[0]), p.rede.no(linha[1])
            return math.hypot((a.x + b.x) / 2 - ex, (a.y + b.y) / 2 - ey)

        restantes = [l for l in p.rede.linhas() if p.rede.linha_ativa(*l)]
        assert max(map(distancia, derrubadas)) <= min(map(distancia, restantes))


def teste_tempestade_nao_derruba_mais_do_que_existe():
    nos = {"U": NoRede(USINA, "U", 0, 0, 0), "C": NoRede(CIDADE, "C", 1, 1, 10)}
    p = nova(Rede.a_partir_de(nos, [("U", "C")]))
    assert p.tempestade() == [("U", "C")]
    assert p.tempestade() == []                 # nada mais de pe
    assert p.ultima_tempestade == []


# ---------- reparos ----------
def teste_reparar_gasta_orcamento():
    p = nova()
    p.rede.derrubar("S1", "C1")
    assert p.pode_reparar("S1", "C1")
    assert p.reparar("S1", "C1")
    assert p.orcamento == ORCAMENTO_INICIAL - 1
    assert p.rede.linha_ativa("S1", "C1") and not p.rede.caidas


def teste_reparar_sem_orcamento_nao_faz_nada():
    p = nova()
    p.rede.derrubar("U", "S1")                  # custa 3
    p.orcamento = 2
    assert not p.pode_reparar("U", "S1")
    assert not p.reparar("U", "S1")
    assert p.orcamento == 2 and ("U", "S1") in p.rede.caidas


def teste_reparar_linha_de_pe_ou_inexistente():
    p = nova()
    assert not p.reparar("U", "S1")             # esta de pe
    assert not p.reparar("C1", "U")             # nao existe
    assert p.orcamento == ORCAMENTO_INICIAL


# ---------- encerrar a rodada ----------
def teste_rodada_com_tudo_aceso():
    p = nova()
    p.confianca = 90
    r = p.encerrar_rodada()
    assert r is not None
    assert r.cidades_atendidas == r.cidades_total == 3
    assert r.populacao_atendida == r.populacao_total == 60
    assert r.pontos == 60 + BONUS_TUDO_ACESO
    assert r.receita == RECEITA_BASE + 3 // 2
    assert r.variacao_confianca == min(RECUPERACAO_CONFIANCA, 10)
    assert p.confianca == 90 + r.variacao_confianca == r.confianca
    assert p.pontos == r.pontos
    assert p.orcamento == ORCAMENTO_INICIAL + r.receita
    assert r.rodada == 1 and p.rodada == 2 and not r.fim


def teste_confianca_nao_passa_do_maximo():
    p = nova()
    r = p.encerrar_rodada()
    assert r is not None
    assert p.confianca == CONFIANCA_MAXIMA and r.variacao_confianca == 0


def teste_rodada_com_cidade_no_escuro():
    p = nova()
    p.rede.derrubar("S1", "C1")                 # C1 (10 de 60) fica sem energia
    r = p.encerrar_rodada()
    assert r is not None
    assert r.cidades_atendidas == 2 and r.populacao_atendida == 50
    assert r.pontos == 50                       # sem bonus
    assert r.variacao_confianca == -math.ceil(PENALIDADE_MAXIMA * (10 / 60))
    assert p.confianca == CONFIANCA_MAXIMA + r.variacao_confianca
    assert r.receita == RECEITA_BASE + 2 // 2


def teste_penalidade_maxima_quando_tudo_apaga():
    p = nova()
    p.rede.derrubar("U", "S1")
    p.rede.derrubar("U", "S2")
    r = p.encerrar_rodada()
    assert r is not None
    assert r.populacao_atendida == 0
    assert r.variacao_confianca == -PENALIDADE_MAXIMA


def teste_proxima_tempestade_comeca_apos_encerrar():
    p = nova()
    p.encerrar_rodada()
    assert p.rodada == 2
    assert len(p.ultima_tempestade) == intensidade(2)
    assert set(p.ultima_tempestade) <= p.rede.caidas


def teste_fim_de_jogo():
    p = nova()
    p.rede.derrubar("U", "S1")
    p.rede.derrubar("U", "S2")
    p.confianca = PENALIDADE_MAXIMA             # a proxima perda zera
    r = p.encerrar_rodada()
    assert r is not None
    assert r.fim and p.fim and p.confianca == 0
    assert p.rodada == 1                        # nao avanca
    assert p.encerrar_rodada() is None
    assert not p.reparar("U", "S1")
    pontos, orcamento = p.pontos, p.orcamento
    p.encerrar_rodada()
    assert (p.pontos, p.orcamento) == (pontos, orcamento)


def teste_log_tem_tamanho_limitado():
    p = Partida(semente=2)
    for _ in range(10):
        p.encerrar_rodada()
        assert len(p.log) <= 6


def teste_mesma_semente_mesma_partida():
    def jogar(semente):
        p = Partida(semente=semente)
        for _ in range(8):
            for l in p.rede.linhas_caidas():
                p.reparar(*l)
            p.encerrar_rodada()
        return (p.rodada, p.pontos, p.orcamento, p.confianca,
                sorted(p.rede.caidas))
    assert jogar(7) == jogar(7)
    assert jogar(7) != jogar(8)


# ---------- equilibrio do jogo (simulacoes) ----------
def jogar(politica, semente, limite=300):
    p = Partida(semente=semente)
    while not p.fim and p.rodada <= limite:
        politica(p)
        p.encerrar_rodada()
    return p


def politica_passiva(p):
    if p.fim:
        return


def politica_gulosa(p):
    """Repara primeiro o que mais devolve populacao por moeda gasta."""
    while True:
        candidatas = [(p.rede.ganho_reparo(u, v) / p.custo(u, v), (u, v))
                      for u, v in p.rede.linhas_caidas() if p.pode_reparar(u, v)]
        if not candidatas:
            return
        candidatas.sort(reverse=True)
        p.reparar(*candidatas[0][1])


def teste_quem_nao_repara_perde_logo():
    for semente in range(30):
        assert jogar(politica_passiva, semente).rodada <= 10


def teste_quem_joga_bem_aguenta_varias_rodadas():
    rodadas = [jogar(politica_gulosa, semente).rodada for semente in range(30)]
    assert min(rodadas) >= 8
    assert sum(rodadas) / len(rodadas) >= 14


def teste_simulacao_aleatoria_mantem_invariantes():
    for semente in range(40):
        rng = random.Random(semente)
        p = Partida(semente=semente)
        todas = set(p.rede.linhas())
        pontos_antes = 0
        while not p.fim and p.rodada < 80:
            for _ in range(rng.randint(0, 4)):
                u, v = rng.choice(p.rede.linhas())
                p.reparar(u, v)
            p.encerrar_rodada()
            assert p.orcamento >= 0
            assert 0 <= p.confianca <= CONFIANCA_MAXIMA
            assert p.pontos >= pontos_antes
            pontos_antes = p.pontos
            assert p.rede.caidas <= todas
            assert p.rede.grafo.num_arestas == len(todas) - len(p.rede.caidas)
            assert 0 <= p.rede.populacao_atendida() <= p.rede.populacao_total()
        assert (not p.fim) or p.confianca == 0


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("teste_")]
    for t in testes:
        t()
        print(f"ok  {t.__name__}")
    print(f"\n{len(testes)} testes passaram")