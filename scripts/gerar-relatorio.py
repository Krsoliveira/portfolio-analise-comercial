"""Gera a pasta definition/ do relatório PBIR (v2: tema escuro, banner, capa, mais tipos de gráfico)."""
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1]) / "AnaliseComercial.Report"
DEF = RAIZ / "definition"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
LARGURA, ALTURA = 1280, 720
MARGEM, ESPACO = 24, 12
LARGURA_UTIL = LARGURA - 2 * MARGEM
TOPO = 156  # abaixo do banner e das segmentações

# Paleta categórica validada no modo escuro sobre a superfície do cartão (skill dataviz), em ordem fixa.
CORES = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
AZUL, LARANJA, AQUA, AMARELO, MAGENTA, VERDE, VIOLETA, VERMELHO = CORES
FUNDO, CARTAO, BANNER, BORDA = "#0b1220", "#131c2e", "#0f1a30", "#223049"
TEXTO, TEXTO_2 = "#e8edf5", "#9aa8bf"

NOTA_PERIODO = "Dados de jan/2020 a jun/2022 · variação compara o mesmo período do ano anterior"


def lit(valor):
    if isinstance(valor, bool):
        return {"expr": {"Literal": {"Value": "true" if valor else "false"}}}
    if isinstance(valor, (int, float)):
        return {"expr": {"Literal": {"Value": f"{valor}D"}}}
    return {"expr": {"Literal": {"Value": "'" + str(valor).replace("'", "''") + "'"}}}


def cor(hexa):
    return {"solid": {"color": lit(hexa)}}


def cor_da_medida(nome):
    return {"solid": {"color": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": nome}}}}}


def medida(nome, tabela="_Medidas"):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": nome}}


def coluna(tabela, nome):
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": nome}}


def projecao(campo, rotulo=None):
    chave = "Measure" if "Measure" in campo else "Column"
    tabela = campo[chave]["Expression"]["SourceRef"]["Entity"]
    prop = campo[chave]["Property"]
    p = {"field": campo, "queryRef": f"{tabela}.{prop}", "nativeQueryRef": rotulo or prop}
    if rotulo:
        p["displayName"] = rotulo
    return p


def M(nome, rotulo=None):
    return projecao(medida(nome), rotulo)


def C(tabela, nome, rotulo=None):
    return projecao(coluna(tabela, nome), rotulo)


class Pagina:
    def __init__(self, nome, titulo, rotulo=None):
        self.nome, self.titulo, self.rotulo, self.visuais = nome, titulo, rotulo or titulo, []

    def add(self, tipo, x, y, w, h, papeis=None, titulo=None, subtitulo=None, ordenar=None, objetos=None,
            extras=None, container=None):
        indice = len(self.visuais)
        visual = {"visualType": tipo, "drillFilterOtherVisuals": True}
        if papeis:
            visual["query"] = {"queryState": {papel: {"projections": proj} for papel, proj in papeis.items()}}
            if ordenar:
                campo, direcao = ordenar
                visual["query"]["sortDefinition"] = {
                    "sort": [{"field": campo, "direction": direcao}], "isDefaultSort": True}
        if objetos:
            visual["objects"] = objetos
        # Esconde a barra de ícones (filtro, modo de foco, mais opções) que aparece ao passar o mouse.
        vco = {"visualHeader": [{"properties": {"show": lit(False)}}], **(container or {})}
        if titulo is not None:
            vco["title"] = [{"properties": {
                "show": lit(True), "text": lit(titulo), "fontColor": cor(TEXTO), "fontSize": lit(13),
                "bold": lit(True), "alignment": lit("left")}}]
        if subtitulo is not None:
            vco["subTitle"] = [{"properties": {
                "show": lit(True), "text": lit(subtitulo), "fontColor": cor(TEXTO_2), "fontSize": lit(9)}}]
        if vco:
            visual["visualContainerObjects"] = vco
        if extras:
            visual.update(extras)
        self.visuais.append({
            "$schema": f"{SCHEMA}/visualContainer/1.0.0/schema.json",
            "name": f"{self.nome}_v{indice:02d}",
            "position": {"x": x, "y": y, "z": indice * 10, "width": w, "height": h, "tabOrder": indice * 10},
            "visual": visual,
        })


# ---------- peças de layout ----------

def retangulo(pagina, x, y, w, h, preenchimento):
    pagina.add("shape", x, y, w, h, objetos={
        "shape": [{"properties": {"tileShape": lit("rectangle")}}],
        "fill": [{"properties": {"show": lit(True)}},
                 {"properties": {"fillColor": cor(preenchimento), "transparency": lit(0)}, "selector": {"id": "default"}}],
        "outline": [{"properties": {"show": lit(False)}}],
    })


def texto(pagina, x, y, w, h, linhas):
    """linhas: lista de (texto, tamanho_pt, negrito, cor)."""
    paragrafos = [{"textRuns": [{"value": t, "textStyle": {
        "fontSize": f"{tam}pt", "fontWeight": "bold" if negrito else "normal", "color": c,
        "fontFamily": "Segoe UI Semibold" if negrito else "Segoe UI"}}]} for t, tam, negrito, c in linhas]
    pagina.add("textbox", x, y, w, h, objetos={"general": [{"properties": {"paragraphs": paragrafos}}]})


def navegador(pagina, x, y, w, h):
    estados = lambda propriedades: [
        {"properties": {k: v for k, v in propriedades["padrao"].items()}, "selector": {"id": "default"}},
        {"properties": {k: v for k, v in propriedades["selecionado"].items()}, "selector": {"id": "selected"}},
    ]
    pagina.add("pageNavigator", x, y, w, h, objetos={
        "fill": estados({"padrao": {"fillColor": cor(CARTAO)}, "selecionado": {"fillColor": cor(AZUL)}}),
        "text": estados({"padrao": {"fontColor": cor(TEXTO_2)}, "selecionado": {"fontColor": cor("#ffffff")}}),
        "outline": estados({"padrao": {"lineColor": cor(BORDA)}, "selecionado": {"lineColor": cor(AZUL)}}),
    })


def banner(pagina, subtitulo):
    retangulo(pagina, 0, 0, LARGURA, 72, BANNER)
    retangulo(pagina, 0, 70, LARGURA, 2, AZUL)
    retangulo(pagina, MARGEM, 16, 5, 40, AZUL)
    texto(pagina, MARGEM + 8, 8, 560, 60, [(pagina.titulo, 22, True, "#ffffff"), (subtitulo, 10, False, TEXTO_2)])
    navegador(pagina, 600, 16, LARGURA - 600 - MARGEM, 40)


def segmentacoes(pagina, campos):
    x = MARGEM
    for tabela, nome in campos:
        pagina.add("slicer", x, 82, 190, 66, {"Values": [C(tabela, nome)]},
                   objetos={"data": [{"properties": {"mode": lit("Dropdown")}}]},
                   extras={"syncGroup": {"groupName": nome, "fieldChanges": True, "filterChanges": True}})
        x += 190 + ESPACO
    texto(pagina, x + 4, 100, LARGURA - MARGEM - x - 4, 40, [(NOTA_PERIODO, 9, False, TEXTO_2)])


def cartao(pagina, x, y, w, h, nome_medida, destaque, selo=None, cor_selo=None, grande=24):
    """Cartão com faixa colorida no topo e, opcionalmente, um selo (texto de uma medida) logo abaixo."""
    altura_valor = h - 28 if selo else h
    pagina.add("card", x, y, w, altura_valor, {"Values": [M(nome_medida)]}, objetos={
        "labels": [{"properties": {"color": cor("#ffffff"), "fontSize": lit(grande), "bold": lit(True)}}],
        "categoryLabels": [{"properties": {"color": cor(TEXTO_2), "fontSize": lit(10)}}],
    })
    if selo:
        cor_texto = cor_da_medida(cor_selo) if cor_selo else cor(TEXTO_2)
        pagina.add("card", x, y + altura_valor, w, 28, {"Values": [M(selo)]}, objetos={
            "labels": [{"properties": {"color": cor_texto, "fontSize": lit(10), "bold": lit(True)}}],
            "categoryLabels": [{"properties": {"show": lit(False)}}],
        })
    retangulo(pagina, x, y, w, 4, destaque)


def fileira_de_cartoes(pagina, y, h, especificacoes):
    n = len(especificacoes)
    w = (LARGURA_UTIL - (n - 1) * ESPACO) // n
    for i, (nome, selo, cor_selo) in enumerate(especificacoes):
        cartao(pagina, MARGEM + i * (w + ESPACO), y, w, h, nome, CORES[i % len(CORES)], selo, cor_selo)


# ---------- gráficos ----------

def rotulos(mostrar=True):
    return {"labels": [{"properties": {"show": lit(mostrar), "color": cor(TEXTO)}}]}


def barras(pagina, tipo, x, y, w, h, categoria, valor, titulo, subtitulo=None, ordenar_por_valor=True, cor_barra=AZUL):
    objetos = {**rotulos(), "dataPoint": [{"properties": {"fill": cor(cor_barra)}}]}
    ordem = (valor["field"], "Descending") if ordenar_por_valor else (categoria["field"], "Ascending")
    pagina.add(tipo, x, y, w, h, {"Category": [categoria], "Y": [valor]}, titulo=titulo, subtitulo=subtitulo,
               ordenar=ordem, objetos=objetos)


def linhas(pagina, x, y, w, h, categoria, valores, titulo, subtitulo=None, serie=None):
    papeis = {"Category": [categoria], "Y": valores}
    if serie:
        papeis["Series"] = [serie]
    objetos = {"legend": [{"properties": {"show": lit(bool(serie)), "position": lit("Top"), "labelColor": cor(TEXTO_2)}}]}
    pagina.add("lineChart", x, y, w, h, papeis, titulo=titulo, subtitulo=subtitulo,
               ordenar=(categoria["field"], "Ascending"), objetos=objetos)


def area(pagina, x, y, w, h, categoria, valor, titulo, subtitulo=None, cor_area=AZUL):
    pagina.add("areaChart", x, y, w, h, {"Category": [categoria], "Y": [valor]}, titulo=titulo, subtitulo=subtitulo,
               ordenar=(categoria["field"], "Ascending"),
               objetos={"dataPoint": [{"properties": {"fill": cor(cor_area)}}],
                        "legend": [{"properties": {"show": lit(False)}}]})


def rosca(pagina, x, y, w, h, categoria, valor, titulo, subtitulo=None):
    pagina.add("donutChart", x, y, w, h, {"Category": [categoria], "Y": [valor]}, titulo=titulo, subtitulo=subtitulo,
               ordenar=(valor["field"], "Descending"),
               objetos={"legend": [{"properties": {"show": lit(True), "position": lit("Bottom"), "labelColor": cor(TEXTO_2)}}],
                        "labels": [{"properties": {"labelStyle": lit("Percent of total"), "color": cor(TEXTO)}}]})


def treemap(pagina, x, y, w, h, grupo, valor, titulo, subtitulo=None):
    # O Desktop colore por categoria e ignora degradê de um matiz neste visual; cada bloco leva o próprio nome,
    # então a cor não é o único canal de identidade.
    pagina.add("treemap", x, y, w, h, {"Group": [grupo], "Values": [valor]}, titulo=titulo, subtitulo=subtitulo,
               ordenar=(valor["field"], "Descending"),
               objetos={"legend": [{"properties": {"show": lit(False)}}],
                        "labels": [{"properties": {"show": lit(True), "color": cor("#ffffff")}}]})


def bolhas(pagina, x, y, w, h, categoria, eixo_x, eixo_y, tamanho, reproducao, titulo, subtitulo=None):
    pagina.add("scatterChart", x, y, w, h,
               {"Category": [categoria], "X": [eixo_x], "Y": [eixo_y], "Size": [tamanho], "Play": [reproducao]},
               titulo=titulo, subtitulo=subtitulo,
               objetos={"dataPoint": [{"properties": {"fill": cor(LARANJA)}}],
                        "categoryLabels": [{"properties": {"show": lit(True), "color": cor(TEXTO)}}],
                        "legend": [{"properties": {"show": lit(False)}}]})


def tabela(pagina, x, y, w, h, colunas, titulo, ordenar, subtitulo=None, larguras=None, fonte=None):
    """larguras: largura em px de cada coluna, na ordem de `colunas` (evita corte e rolagem horizontal)."""
    cabecalho = {"fontColor": cor("#ffffff"), "backColor": cor(BANNER)}
    valores = {"fontColor": cor(TEXTO), "backColor": cor(CARTAO), "backColorSecondary": cor("#162238")}
    if fonte:
        cabecalho["fontSize"] = lit(fonte)
        valores["fontSize"] = lit(fonte)
    objetos = {"columnHeaders": [{"properties": cabecalho}],
               "values": [{"properties": valores}],
               "grid": [{"properties": {"gridVertical": lit(False), "gridHorizontalColor": cor(BORDA)}}]}
    if larguras:
        objetos["columnWidth"] = [{"properties": {"value": lit(largura)}, "selector": {"metadata": coluna_["queryRef"]}}
                                  for coluna_, largura in zip(colunas, larguras)]
    pagina.add("tableEx", x, y, w, h, {"Values": colunas}, titulo=titulo, subtitulo=subtitulo,
               ordenar=(ordenar["field"], "Descending"), objetos=objetos)


FILTROS_PADRAO = [("dCalendario", "Ano"), ("dLojas", "Continente"), ("dProdutos", "Tipo do Produto")]
ANO, MES = C("dCalendario", "Ano"), C("dCalendario", "Mês")
ANO_MES = C("dCalendario", "Ano Mês", "Mês")


# ---------- páginas ----------

def pagina_capa():
    p = Pagina("capa", "Capa")
    retangulo(p, 0, 0, LARGURA, ALTURA, BANNER)
    retangulo(p, 0, 0, 14, ALTURA, AZUL)
    texto(p, 64, 70, 760, 200, [
        ("VÉRTICE ELETRO", 14, True, AZUL),
        ("Análise comercial", 44, True, "#ffffff"),
        ("Faturamento, lucro, clientes e devoluções de uma rede de 306 lojas em 34 países · 2020 a 1º sem. 2022", 13, False, TEXTO_2),
    ])
    y = 300
    w = (LARGURA - 64 - MARGEM - 2 * 16) // 3
    for i, (nome, selo) in enumerate([("Faturamento", "Selo Var Faturamento"), ("Lucro", "Selo Var Lucro"),
                                        ("Clientes Ativos", None)]):
        cartao(p, 64 + i * (w + 16), y, w, 130, nome, CORES[i], selo,
               {"Selo Var Faturamento": "Cor Var Faturamento", "Selo Var Lucro": "Cor Var Lucro"}.get(selo), grande=34)
    navegador(p, 64, 470, LARGURA - 64 - MARGEM, 56)
    texto(p, 64, 548, 1100, 120, [
        ("Como navegar", 12, True, "#ffffff"),
        ("Use os botões para trocar de página e as listas de filtro de cada página para recortar por ano, continente e tipo de produto.", 11, False, TEXTO_2),
        ("Na página Produtos, aperte ▶ no gráfico de bolhas para ver faturamento e margem evoluírem ano a ano.", 11, False, TEXTO_2),
        ("Dados de estudo de um curso de Power BI, com empresa e marca fictícias.", 10, False, TEXTO_2),
    ])
    return p


def pagina_resumo():
    p = Pagina("resumo", "Resumo executivo", "Resumo")
    banner(p, "Como estão faturamento, lucro e devoluções da rede")
    segmentacoes(p, FILTROS_PADRAO)
    fileira_de_cartoes(p, TOPO, 104, [
        ("Faturamento", "Selo Var Faturamento", "Cor Var Faturamento"),
        ("Lucro", "Selo Var Lucro", "Cor Var Lucro"),
        ("Margem %", "Selo Margem", None),
        ("Pedidos", "Selo Pedidos", None),
        ("Ticket Médio", "Selo Ticket", None),
        ("Taxa de Devolução", "Selo Devolução", None),
    ])
    y = TOPO + 104 + ESPACO
    h_total = ALTURA - MARGEM - y
    wl = 780
    h1 = 240
    area(p, MARGEM, y, wl, h1, ANO_MES, M("Faturamento"), "Faturamento mês a mês",
         "Linha do tempo de jan/2020 a jun/2022")
    linhas(p, MARGEM, y + h1 + ESPACO, wl, h_total - h1 - ESPACO, MES, [M("Faturamento")],
           "Sazonalidade: um traço por ano", "Cada ano sobreposto, de janeiro a dezembro", serie=ANO)
    xr = MARGEM + wl + ESPACO
    wr = LARGURA - MARGEM - xr
    hr = (h_total - ESPACO) // 2
    rosca(p, xr, y, wr, hr, C("dLojas", "Continente"), M("Faturamento"), "Faturamento por continente",
          "Participação no total")
    treemap(p, xr, y + hr + ESPACO, wr, h_total - hr - ESPACO, C("dProdutos", "Tipo do Produto"),
            M("Faturamento"), "Faturamento por tipo de produto", "Tamanho do bloco = faturamento")
    return p


def pagina_produtos():
    p = Pagina("produtos", "Produtos")
    banner(p, "Quais produtos e categorias sustentam o faturamento e a margem")
    segmentacoes(p, FILTROS_PADRAO)
    y = TOPO
    h_total = ALTURA - MARGEM - y
    h1 = 270
    wb = 460
    barras(p, "clusteredBarChart", MARGEM, y, wb, h1, C("dProdutos", "Produto"),
           M("Faturamento Top 10 Produtos", "Faturamento"), "Top 10 produtos", "Maiores faturamentos no filtro atual")
    x2 = MARGEM + wb + ESPACO
    bolhas(p, x2, y, LARGURA - MARGEM - x2, h1, C("dProdutos", "Tipo do Produto"), M("Faturamento"),
           M("Margem %"), M("Qtd Vendida"), ANO, "Faturamento × margem por tipo de produto",
           "Aperte ▶ no canto inferior esquerdo para ver a evolução ano a ano")
    y2 = y + h1 + ESPACO
    h2 = h_total - h1 - ESPACO
    barras(p, "clusteredBarChart", MARGEM, y2, 400, h2, C("dProdutos", "Tipo do Produto"), M("Margem %"),
           "Margem por tipo de produto", cor_barra=AQUA)
    x3 = MARGEM + 400 + ESPACO
    tabela(p, x3, y2, LARGURA - MARGEM - x3, h2,
           [C("dProdutos", "Produto"), M("Faturamento"), M("Margem %"), M("% Acumulado"), M("Classe ABC")],
           "Curva ABC de produtos", M("Faturamento"), "Classe A: até 80% do faturamento acumulado · B: até 95% · C: o restante")
    return p


def pagina_lojas():
    p = Pagina("lojas", "Lojas e países", "Lojas")
    banner(p, "Onde a rede vende mais e quais lojas lideram")
    segmentacoes(p, [("dCalendario", "Ano"), ("dLojas", "Tipo de Loja"), ("dProdutos", "Tipo do Produto")])
    y = TOPO
    h_total = ALTURA - MARGEM - y
    wl = 520
    treemap(p, MARGEM, y, wl, h_total, C("dLojas", "País"), M("Faturamento"), "Faturamento por país",
            "Os 34 países; o tamanho do bloco é o faturamento")
    xr = MARGEM + wl + ESPACO
    wr = LARGURA - MARGEM - xr
    h1 = 210
    wd = 300
    rosca(p, xr, y, wd, h1, C("dLojas", "Tipo de Loja"), M("Faturamento"), "Loja física × online")
    barras(p, "clusteredBarChart", xr + wd + ESPACO, y, wr - wd - ESPACO, h1, C("dLojas", "Continente"),
           M("Faturamento por Colaborador"), "Faturamento por colaborador", "Produtividade da equipe por continente",
           cor_barra=AMARELO)
    tabela(p, xr, y + h1 + ESPACO, wr, h_total - h1 - ESPACO,
           [M("Ranking Loja", "#"), C("dLojas", "Nome da Loja", "Loja"), C("dLojas", "País"), M("Faturamento"),
            M("Lucro"), M("Pedidos"), M("Taxa de Devolução")],
           "Ranking de lojas", M("Faturamento"), "Ordenado por faturamento",
           larguras=[28, 138, 104, 120, 120, 58, 85], fonte=10)
    return p


def pagina_clientes():
    p = Pagina("clientes", "Clientes")
    banner(p, "Quem compra e quanto cada perfil gasta")
    segmentacoes(p, FILTROS_PADRAO)
    fileira_de_cartoes(p, TOPO, 84, [
        ("Clientes Ativos", None, None), ("Faturamento por Cliente", None, None),
        ("Pedidos por Cliente", None, None), ("Ticket Médio", None, None)])
    y = TOPO + 84 + ESPACO
    h_total = ALTURA - MARGEM - y
    h1 = (h_total - ESPACO) // 2
    w3 = (LARGURA_UTIL - 2 * ESPACO) // 3
    barras(p, "clusteredColumnChart", MARGEM, y, w3 + 60, h1, C("dClientes", "Faixa Etária"),
           M("Faturamento por Cliente"), "Gasto por cliente, por faixa etária", "Quem gasta mais em média",
           ordenar_por_valor=False)
    barras(p, "clusteredBarChart", MARGEM + w3 + 60 + ESPACO, y, w3 + 40, h1, C("dClientes", "Nível Escolar"),
           M("Faturamento por Cliente"), "Gasto por cliente, por escolaridade", cor_barra=AQUA,
           ordenar_por_valor=False)
    x3 = MARGEM + 2 * w3 + 100 + 2 * ESPACO
    rosca(p, x3, y, LARGURA - MARGEM - x3, h1, C("dClientes", "Gênero"), M("Clientes Ativos"), "Clientes por gênero")
    y2 = y + h1 + ESPACO
    h2 = h_total - h1 - ESPACO
    area(p, MARGEM, y2, 760, h2, ANO_MES, M("Clientes Ativos"), "Clientes ativos por mês",
         "Quantos clientes diferentes compraram em cada mês", cor_area=VIOLETA)
    rosca(p, MARGEM + 760 + ESPACO, y2, LARGURA_UTIL - 760 - ESPACO, h2, C("dClientes", "Estado Civil"),
          M("Clientes Ativos"), "Clientes por estado civil")
    return p


def pagina_devolucoes():
    p = Pagina("devolucoes", "Devoluções")
    banner(p, "Quanto volta, por quê e em quais produtos")
    segmentacoes(p, FILTROS_PADRAO)
    fileira_de_cartoes(p, TOPO, 84, [
        ("Qtd Devolvida", None, None), ("Taxa de Devolução", None, None),
        ("Valor Devolvido", None, None), ("% do Faturamento Devolvido", None, None)])
    y = TOPO + 84 + ESPACO
    h_total = ALTURA - MARGEM - y
    h1 = (h_total - ESPACO) // 2
    rosca(p, MARGEM, y, 400, h1, C("fDevolucoes", "Motivo Devolução", "Motivo"), M("Qtd Devolvida"),
          "Por que devolvem", "Unidades devolvidas por motivo")
    x2 = MARGEM + 400 + ESPACO
    area(p, x2, y, LARGURA - MARGEM - x2, h1, C("dCalendario", "Ano Mês", "Mês"), M("Taxa de Devolução"),
         "Taxa de devolução por mês", "Unidades devolvidas ÷ vendidas", cor_area=VERMELHO)
    y2 = y + h1 + ESPACO
    h2 = h_total - h1 - ESPACO
    barras(p, "clusteredBarChart", MARGEM, y2, 400, h2, C("dProdutos", "Tipo do Produto"),
           M("Taxa de Devolução"), "Taxa de devolução por tipo", cor_barra=VERMELHO)
    tabela(p, x2, y2, LARGURA - MARGEM - x2, h2,
           [C("dProdutos", "Produto"), M("Qtd Devolvida"), M("Taxa de Devolução"), M("Valor Devolvido")],
           "Produtos mais devolvidos", M("Qtd Devolvida"))
    return p


# ---------- tema e escrita ----------

def escrever(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def tema():
    sem_moldura = {"background": [{"show": False}], "border": [{"show": False}]}
    return {
        "name": "Analise Comercial Escuro",
        "dataColors": CORES,
        "foreground": TEXTO,
        "foregroundNeutralSecondary": TEXTO_2,
        "background": CARTAO,
        "backgroundLight": FUNDO,
        "tableAccent": AZUL,
        "good": VERDE, "neutral": AMARELO, "bad": VERMELHO,
        "textClasses": {
            "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 24, "color": "#ffffff"},
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 13, "color": TEXTO},
            "header": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": TEXTO},
            "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": TEXTO_2},
        },
        "visualStyles": {
            "page": {"*": {
                "background": [{"color": {"solid": {"color": FUNDO}}, "transparency": 0}],
                "outspace": [{"color": {"solid": {"color": FUNDO}}, "transparency": 0}]}},
            "*": {"*": {
                "background": [{"show": True, "color": {"solid": {"color": CARTAO}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": BORDA}}, "radius": 0}],
                "padding": [{"top": 6, "bottom": 6, "left": 12, "right": 12}],
                "title": [{"fontColor": {"solid": {"color": TEXTO}}, "fontSize": 13}],
                "valueAxis": [{"gridlineColor": {"solid": {"color": BORDA}}, "labelColor": {"solid": {"color": TEXTO_2}},
                               "showAxisTitle": False}],
                "categoryAxis": [{"labelColor": {"solid": {"color": TEXTO_2}}, "showAxisTitle": False,
                                  "lineColor": {"solid": {"color": BORDA}}}],
                "legend": [{"labelColor": {"solid": {"color": TEXTO_2}}}]}},
            "textbox": {"*": {**sem_moldura, "padding": [{"top": 0, "bottom": 0, "left": 8, "right": 8}]}},
            "shape": {"*": sem_moldura},
            "pageNavigator": {"*": sem_moldura},
            "slicer": {"*": {
                "items": [{"fontColor": {"solid": {"color": TEXTO}}, "background": {"solid": {"color": FUNDO}}}],
                "header": [{"fontColor": {"solid": {"color": TEXTO_2}}, "show": True}],
                "padding": [{"top": 4, "bottom": 4, "left": 10, "right": 10}]}},
            "card": {"*": {
                "padding": [{"top": 8, "bottom": 0, "left": 14, "right": 8}],
                "labels": [{"color": {"solid": {"color": "#ffffff"}}, "fontSize": 24}],
                "categoryLabels": [{"color": {"solid": {"color": TEXTO_2}}, "fontSize": 10}]}},
            "lineChart": {"*": {"lineStyles": [{"strokeWidth": 3}]}},
            "clusteredBarChart": {"*": {"valueAxis": [{"show": False}]}},
            "clusteredColumnChart": {"*": {"valueAxis": [{"show": False}]}},
        },
    }


def main():
    if DEF.exists():
        shutil.rmtree(DEF)
    paginas = [pagina_capa(), pagina_resumo(), pagina_produtos(), pagina_lojas(), pagina_clientes(),
               pagina_devolucoes()]
    escrever(DEF / "version.json", {"$schema": f"{SCHEMA}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    escrever(DEF / "report.json", {
        "$schema": f"{SCHEMA}/report/1.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY23SU04", "reportVersionAtImport": "5.43", "type": "SharedResources"},
            "customTheme": {"name": "Tema.json", "reportVersionAtImport": "5.43", "type": "RegisteredResources"},
        },
        "layoutOptimization": "None",
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY23SU04", "path": "BaseThemes/CY23SU04.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "Tema.json", "path": "Tema.json", "type": "CustomTheme"}]},
        ],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    })
    escrever(DEF / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p.nome for p in paginas], "activePageName": paginas[0].nome})
    for p in paginas:
        escrever(DEF / "pages" / p.nome / "page.json", {
            "$schema": f"{SCHEMA}/page/1.0.0/schema.json",
            "name": p.nome, "displayName": p.rotulo, "displayOption": "FitToPage",
            "height": ALTURA, "width": LARGURA})
        for v in p.visuais:
            escrever(DEF / "pages" / p.nome / "visuals" / v["name"] / "visual.json", v)
    escrever(RAIZ / "StaticResources" / "RegisteredResources" / "Tema.json", tema())
    print(f"{len(paginas)} paginas, {sum(len(p.visuais) for p in paginas)} visuais")


if __name__ == "__main__":
    main()
