import random

from rede import CIDADE, SUBESTACAO, USINA, NoRede, Rede, gerar_rede


def rede_exemplo():
    """
        U --> S1 --> C1 (10)
        |      \\
        |       --> C2 (20) <-- S2
        --------> S2 --> C3 (30)
    """
    nos = {
        "U": NoRede(USINA, "Usina", 0.0, 0.5, 0),
        "S1": NoRede(SUBESTACAO, "Sub. A", 0.3, 0.3, 0),
        "S2": NoRede(SUBESTACAO, "Sub. B", 0.3, 0.7, 0),
        "C1": NoRede(CIDADE, "Um", 0.8, 0.2, 10),
        "C2": NoRede(CIDADE, "Dois", 0.8, 0.5, 20),
        "C3": NoRede(CIDADE, "Tres", 0.8, 0.8, 30),
    }
    linhas = [("U", "S1"), ("U", "S2"), ("S1", "C1"), ("S1", "C2"),
              ("S2", "C2"), ("S2", "C3")]
    return Rede.a_partir_de(nos, linhas)


# ---------- dados e energia ----------
def teste_dados_basicos():
    r = rede_exemplo()
    assert r.usinas() == ["U"]
    assert r.cidades() == ["C1", "C2", "C3"]
    assert r.populacao_total() == 60
    assert r.tipo("S1") == SUBESTACAO and r.no("C2").nome == "Dois"
    assert len(r.linhas()) == 6 and r.caidas == set()


def teste_energia_chega_a_todos():
    r = rede_exemplo()
    e = r.energia()
    assert e.dist == {"U": 0, "S1": 1, "S2": 1, "C1": 2, "C2": 2, "C3": 2}
    assert r.populacao_atendida() == 60
    assert r.cidades_atendidas() == ["C1", "C2", "C3"]
    assert r.regioes_apagadas() == []


def teste_derrubar_e_reparar():
    r = rede_exemplo()
    assert r.derrubar("S1", "C1")
    assert not r.linha_ativa("S1", "C1")
    assert r.linhas_caidas() == [("S1", "C1")]
    assert not r.derrubar("S1", "C1")          # ja esta caida
    assert not r.derrubar("C1", "S1")          # linha que nao existe
    assert r.populacao_atendida() == 50
    assert r.reparar("S1", "C1")
    assert r.linha_ativa("S1", "C1") and r.caidas == set()
    assert not r.reparar("S1", "C1")           # nao estava caida
    assert r.populacao_atendida() == 60


def teste_redundancia_mantem_cidade_acesa():
    r = rede_exemplo()
    r.derrubar("S1", "C2")                     # C2 ainda recebe por S2
    assert "C2" in r.energia().dist
    assert r.energia().dist["C2"] == 2
    r.derrubar("S2", "C2")                     # agora sim apaga
    assert "C2" not in r.energia().dist
    assert r.populacao_atendida() == 40


def teste_energia_so_flui_no_sentido_da_linha():
    nos = {"U": NoRede(USINA, "U", 0, 0, 0), "C": NoRede(CIDADE, "C", 1, 1, 10)}
    r = Rede.a_partir_de(nos, [("C", "U")])     # linha ao contrario
    assert "C" not in r.energia().dist
    assert r.populacao_atendida() == 0


def teste_duas_usinas():
    nos = {
        "U1": NoRede(USINA, "A", 0, 0, 0), "U2": NoRede(USINA, "B", 0, 1, 0),
        "C1": NoRede(CIDADE, "X", 1, 0, 10), "C2": NoRede(CIDADE, "Y", 1, 1, 10),
    }
    r = Rede.a_partir_de(nos, [("U1", "C1"), ("U2", "C2")])
    assert r.energia().dist == {"U1": 0, "U2": 0, "C1": 1, "C2": 1}
    r.derrubar("U1", "C1")
    assert r.cidades_atendidas() == ["C2"]


# ---------- regioes apagadas (componentes conectados) ----------
def teste_regiao_apagada_inclui_o_que_esta_ligado():
    r = rede_exemplo()
    r.derrubar("U", "S1")                      # S1 e C1 ficam sem usina
    regioes = r.regioes_apagadas()
    assert len(regioes) == 1
    assert sorted(regioes[0].vertices) == ["C1", "S1"]
    assert regioes[0].cidades == 1 and regioes[0].populacao == 10


def teste_regioes_separadas():
    r = rede_exemplo()
    r.derrubar("U", "S1")
    r.derrubar("S2", "C3")
    regioes = r.regioes_apagadas()
    assert len(regioes) == 2
    assert sorted(sorted(g.vertices) for g in regioes) == [["C1", "S1"], ["C3"]]
    assert sorted(g.populacao for g in regioes) == [10, 30]


def teste_regiao_sem_cidade():
    nos = {
        "U": NoRede(USINA, "U", 0, 0, 0), "S": NoRede(SUBESTACAO, "S", 1, 0, 0),
        "C": NoRede(CIDADE, "C", 2, 0, 10),
    }
    r = Rede.a_partir_de(nos, [("U", "S"), ("S", "C")])
    r.derrubar("U", "S")
    r.derrubar("S", "C")
    regioes = r.regioes_apagadas()
    assert sorted(g.vertices[0] for g in regioes) == ["C", "S"]   # duas ilhas
    assert sum(g.cidades for g in regioes) == 1


def teste_reparar_une_as_regioes():
    r = rede_exemplo()
    r.derrubar("U", "S1")
    assert len(r.regioes_apagadas()) == 1
    r.reparar("U", "S1")
    assert r.regioes_apagadas() == []


# ---------- impacto (DFS e grafo reverso) ----------
def teste_dependentes_dfs():
    r = rede_exemplo()
    assert r.dependentes("S1") == ["C1", "C2"]
    assert set(r.dependentes("U")) == {"S1", "S2", "C1", "C2", "C3"}
    assert r.dependentes("C1") == []


def teste_fornecedores_grafo_reverso():
    r = rede_exemplo()
    assert set(r.fornecedores("C2")) == {"S1", "S2", "U"}
    assert set(r.fornecedores("C1")) == {"S1", "U"}
    assert r.fornecedores("U") == []
    assert r.usinas_ligadas("C2") == ["U"]


def teste_fornecedores_muda_com_a_linha_caida():
    r = rede_exemplo()
    r.derrubar("S1", "C2")
    assert set(r.fornecedores("C2")) == {"S2", "U"}
    r.derrubar("U", "S2")
    assert set(r.fornecedores("C2")) == {"S2"}
    assert r.usinas_ligadas("C2") == []


def teste_perda_se_cair():
    r = rede_exemplo()
    assert r.perda_se_cair("S1") == 10        # C2 continua por S2
    assert r.perda_se_cair("S2") == 30        # C2 continua por S1
    assert r.perda_se_cair("U") == 60
    assert r.populacao_atendida() == 60       # a consulta nao altera a rede
    assert r.grafo.num_arestas == 6


def teste_pontos_criticos_em_ordem():
    r = rede_exemplo()
    assert r.pontos_criticos() == [("U", 60), ("S2", 30), ("S1", 10)]


def teste_ganho_de_reparo():
    r = rede_exemplo()
    r.derrubar("U", "S1")
    r.derrubar("S2", "C3")
    assert r.ganho_reparo("U", "S1") == 10    # volta C1
    assert r.ganho_reparo("S2", "C3") == 30   # volta C3
    assert r.ganho_reparo("U", "S2") == 0     # nao esta caida
    assert r.caidas == {("U", "S1"), ("S2", "C3")}   # nada foi alterado


def teste_ganho_zero_quando_ha_alternativa():
    r = rede_exemplo()
    r.derrubar("S1", "C2")                    # C2 segue acesa por S2
    assert r.ganho_reparo("S1", "C2") == 0


# ---------- geracao do mapa ----------
def teste_mapa_estrutura():
    for semente in range(150):
        r = gerar_rede(random.Random(semente))
        assert len(r.usinas()) == 2 and len(r.cidades()) == 6
        assert len(r.grafo) == 15
        nomes = [r.no(v).nome for v in r.grafo.vertices()]
        assert len(set(nomes)) == len(nomes)
        for v in r.grafo.vertices():
            no = r.no(v)
            assert 0 <= no.x <= 1 and 0 <= no.y <= 1
            if no.tipo == CIDADE:
                assert 10 <= no.populacao <= 60
            else:
                assert no.populacao == 0


def teste_mapa_tudo_comeca_com_energia():
    for semente in range(150):
        r = gerar_rede(random.Random(semente))
        assert len(r.energia().dist) == len(r.grafo)
        assert r.populacao_atendida() == r.populacao_total()
        assert r.regioes_apagadas() == []


def teste_mapa_linhas_vao_sempre_para_a_direita():
    for semente in range(150):
        r = gerar_rede(random.Random(semente))
        for u, v in r.linhas():
            assert r.no(u).x < r.no(v).x
        for v in r.grafo.vertices():
            if r.tipo(v) != USINA:
                assert r.grafo.grau_entrada(v) >= 1
            if r.tipo(v) != CIDADE:
                assert r.grafo.grau_saida(v) >= 1


def teste_mapa_tem_redundancia():
    # em quase todos os mapas existe pelo menos uma cidade com dois fornecedores
    com_reserva = 0
    for semente in range(100):
        r = gerar_rede(random.Random(semente))
        if any(r.grafo.grau_entrada(c) >= 2 for c in r.cidades()):
            com_reserva += 1
    assert com_reserva >= 95


def teste_mapa_reproduzivel_pela_semente():
    a = gerar_rede(random.Random(42))
    b = gerar_rede(random.Random(42))
    c = gerar_rede(random.Random(43))
    assert a.linhas() == b.linhas()
    assert [a.no(v) for v in a.grafo.vertices()] == \
        [b.no(v) for v in b.grafo.vertices()]
    assert a.linhas() != c.linhas() or \
        [a.no(v) for v in a.grafo.vertices()] != [c.no(v) for v in c.grafo.vertices()]


def teste_simulacao_aleatoria_mantem_consistencia():
    rng = random.Random(9)
    r = gerar_rede(random.Random(5))
    todas = set(r.linhas())
    for _ in range(500):
        u, v = rng.choice(r.linhas())
        if rng.random() < 0.5:
            r.derrubar(u, v)
        else:
            r.reparar(u, v)
        ativas = {l for l in todas if r.linha_ativa(*l)}
        assert ativas | r.caidas == todas and not (ativas & r.caidas)
        assert r.grafo.num_arestas == len(ativas)
        assert 0 <= r.populacao_atendida() <= r.populacao_total()
        apagadas = sum(g.populacao for g in r.regioes_apagadas())
        assert apagadas == r.populacao_total() - r.populacao_atendida()


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("teste_")]
    for t in testes:
        t()
        print(f"ok  {t.__name__}")
    print(f"\n{len(testes)} testes passaram")