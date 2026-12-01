# -*- coding: utf-8 -*-
"""
Gera o PDF do orçamento (Serralheria Leão) com layout profissional.

Uso:
    from pdf_orcamento import gerar_pdf_orcamento
    gerar_pdf_orcamento(filename, cliente, telefone, cidade, data, medida,
                        area, telha, cobertura, com_nota, itens, total)

Compatível com fpdf 1.7.2 e fpdf2 (usa só fontes padrão: Arial/Helvetica).
O logo (logo_leao.png) deve ficar na mesma pasta deste arquivo.
"""
import os
import sys
import unicodedata

from fpdf import FPDF

# Paleta
DARK = (30, 30, 30)
GOLD = (184, 146, 46)
CREAM = (248, 244, 234)
GRAY = (110, 110, 110)
LINE = (222, 216, 200)
WHITE = (255, 255, 255)

PAGE_W = 210
MARGIN = 15
CONTENT_W = PAGE_W - 2 * MARGIN  # 180


def _t(texto):
    """Garante texto compatível com latin-1 (acentos do português são mantidos)."""
    texto = "" if texto is None else str(texto)
    trocas = {"\u2022": "-", "\u2013": "-", "\u2014": "-", "\u2018": "'",
              "\u2019": "'", "\u201c": '"', "\u201d": '"'}
    saida = []
    for ch in texto:
        ch = trocas.get(ch, ch)
        try:
            ch.encode("latin-1")
            saida.append(ch)
        except UnicodeEncodeError:
            base = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode("ascii")
            saida.append(base)
    return "".join(saida)


def _recurso(nome):
    """Acha um arquivo tanto rodando o .py quanto dentro do .exe do PyInstaller."""
    bases = [getattr(sys, "_MEIPASS", None),
             os.path.dirname(os.path.abspath(__file__)),
             os.getcwd()]
    for base in bases:
        if base:
            caminho = os.path.join(base, nome)
            if os.path.exists(caminho):
                return caminho
    return None


def _ajustar(pdf, texto, largura, estilo="B", tam=10, minimo=7):
    """Diminui a fonte (e corta com ...) para o texto caber na largura."""
    texto = _t(texto)
    t = tam
    while t >= minimo:
        pdf.set_font("Arial", estilo, t)
        if pdf.get_string_width(texto) <= largura:
            return texto
        t -= 0.5
    pdf.set_font("Arial", estilo, minimo)
    cortado = texto
    while cortado and pdf.get_string_width(cortado + "...") > largura:
        cortado = cortado[:-1]
    return cortado + "..."


def _texto(pdf, x, y, w, h, txt, estilo="", tam=10, cor=DARK, alinhar="L"):
    pdf.set_font("Arial", estilo, tam)
    pdf.set_text_color(*cor)
    pdf.set_xy(x, y)
    pdf.cell(w, h, _t(txt), border=0, ln=0, align=alinhar)


def _titulo_secao(pdf, y, titulo):
    _texto(pdf, MARGIN, y, CONTENT_W, 7, titulo, "B", 12, DARK)
    pdf.set_fill_color(*GOLD)
    pdf.rect(MARGIN, y + 8, 18, 0.9, "F")


def _card(pdf, x, y, w, h, titulo, linhas):
    pdf.set_fill_color(*CREAM)
    pdf.rect(x, y, w, h, "F")
    pdf.set_fill_color(*GOLD)
    pdf.rect(x, y, 1.3, h, "F")
    _texto(pdf, x + 6, y + 2.5, w - 8, 5, titulo, "B", 8, GOLD)

    y_linha = y + 10
    altura = 7.4
    larg_label = 24
    larg_valor = w - 6 - larg_label - 3
    for i, (rotulo, valor) in enumerate(linhas):
        _texto(pdf, x + 6, y_linha, larg_label, altura, rotulo, "", 8.5, GRAY)
        txt = _ajustar(pdf, valor, larg_valor, "B", 10, 7)
        pdf.set_text_color(*DARK)
        pdf.set_xy(x + 6 + larg_label, y_linha)
        pdf.cell(larg_valor, altura, txt, border=0, ln=0, align="L")
        y_linha += altura
        if i < len(linhas) - 1:
            pdf.set_draw_color(*LINE)
            pdf.set_line_width(0.2)
            pdf.line(x + 6, y_linha, x + w - 4, y_linha)


def _bullet(pdf, x, y_centro):
    pdf.set_fill_color(*GOLD)
    pdf.rect(x, y_centro - 0.8, 1.6, 1.6, "F")


def gerar_pdf_orcamento(filename, cliente, telefone, cidade, data, medida,
                        area, telha, cobertura, com_nota, itens, total):
    """
    itens: lista de (nome, valor_formatado), ex.: [("COBERTURA", "R$ 21.552,62"), ...]
    total: valor total já formatado, ex.: "R$ 61.498,19"
    data:  texto da data/hora, ex.: "27/11/2026 16:12"
    """
    pdf = FPDF("P", "mm", "A4")
    pdf.set_auto_page_break(False)
    pdf.set_margins(MARGIN, MARGIN, MARGIN)
    pdf.add_page()

    # ---------- Cabeçalho ----------
    _texto(pdf, MARGIN, 13, 110, 11, "ORÇAMENTO", "B", 26, DARK)
    _texto(pdf, MARGIN, 25, 110, 7, "GALPÃO PRÉ-MOLDADO", "B", 12, GOLD)

    logo = _recurso("logo_leao.png")
    if logo:
        try:
            pdf.image(logo, x=PAGE_W - MARGIN - 48, y=8, w=48)
        except Exception as e:
            print(f"Aviso: não foi possível inserir o logo: {e}")

    pdf.set_fill_color(*GOLD)
    pdf.rect(MARGIN, 36, CONTENT_W, 0.9, "F")

    # ---------- Cards de informações ----------
    y_cards = 44
    h_cards = 47
    larg_card = 88
    _card(pdf, MARGIN, y_cards, larg_card, h_cards, "DADOS DO CLIENTE", [
        ("Cliente", cliente),
        ("Telefone", telefone),
        ("Cidade", cidade),
        ("Data", data),
        ("Validade", "10 dias"),
    ])
    _card(pdf, MARGIN + larg_card + 4, y_cards, larg_card, h_cards, "DADOS DO GALPÃO", [
        ("Medida", medida),
        ("Área", area),
        ("Telha", telha),
        ("Cobertura", cobertura),
        ("Com nota", com_nota),
    ])

    # ---------- Resumo do orçamento ----------
    y = y_cards + h_cards + 9
    _titulo_secao(pdf, y, "RESUMO DO ORÇAMENTO")
    y += 13

    col_item = 120
    col_valor = CONTENT_W - col_item

    pdf.set_fill_color(*DARK)
    pdf.rect(MARGIN, y, CONTENT_W, 9, "F")
    _texto(pdf, MARGIN + 4, y, col_item - 4, 9, "ITEM", "B", 9, WHITE)
    _texto(pdf, MARGIN + col_item, y, col_valor - 4, 9, "VALOR", "B", 9, WHITE, "R")
    y += 9

    # com 6 ou mais itens (ex.: portão), as linhas ficam um pouco mais baixas para caber na página
    altura_linha = 9 if len(itens) <= 5 else 8
    for i, (nome, valor) in enumerate(itens):
        if i % 2 == 0:
            pdf.set_fill_color(*WHITE)
        else:
            pdf.set_fill_color(*CREAM)
        pdf.rect(MARGIN, y, CONTENT_W, altura_linha, "F")
        _texto(pdf, MARGIN + 4, y, col_item - 4, altura_linha, nome, "", 10, DARK)
        _texto(pdf, MARGIN + col_item, y, col_valor - 4, altura_linha, valor, "", 10, DARK, "R")
        pdf.set_draw_color(*LINE)
        pdf.set_line_width(0.2)
        pdf.line(MARGIN, y + altura_linha, MARGIN + CONTENT_W, y + altura_linha)
        y += altura_linha

    # Total em destaque
    pdf.set_fill_color(*GOLD)
    pdf.rect(MARGIN, y, CONTENT_W, 13, "F")
    _texto(pdf, MARGIN + 4, y, col_item - 4, 13, "VALOR TOTAL DO ORÇAMENTO", "B", 11, WHITE)
    _texto(pdf, MARGIN + col_item - 20, y, col_valor + 16, 13, total, "B", 15, WHITE, "R")
    y += 13

    # ---------- Condições comerciais ----------
    y += 10
    _titulo_secao(pdf, y, "CONDIÇÕES COMERCIAIS")
    y += 13

    h_box = 32
    # Pagamento
    pdf.set_fill_color(*CREAM)
    pdf.rect(MARGIN, y, larg_card, h_box, "F")
    pdf.set_fill_color(*GOLD)
    pdf.rect(MARGIN, y, 1.3, h_box, "F")
    _texto(pdf, MARGIN + 6, y + 2.5, 60, 5, "PAGAMENTO", "B", 8, GOLD)
    pagamentos = [("50%", "Entrada na assinatura do contrato"),
                  ("25%", "No início da obra"),
                  ("25%", "Na conclusão da obra")]
    yp = y + 10
    for perc, desc in pagamentos:
        _texto(pdf, MARGIN + 6, yp, 14, 6.5, perc, "B", 12, GOLD)
        _texto(pdf, MARGIN + 22, yp, larg_card - 25, 6.5, desc, "", 9, DARK)
        yp += 7.2

    # Prazo
    x2 = MARGIN + larg_card + 4
    pdf.set_fill_color(*CREAM)
    pdf.rect(x2, y, larg_card, h_box, "F")
    pdf.set_fill_color(*GOLD)
    pdf.rect(x2, y, 1.3, h_box, "F")
    _texto(pdf, x2 + 6, y + 2.5, 60, 5, "PRAZO", "B", 8, GOLD)
    prazos = ["90 dias úteis após a assinatura do contrato;",
              "Em caso de projeto, 90 dias após a entrega do projeto;"]
    yz = y + 11
    for p in prazos:
        _bullet(pdf, x2 + 6, yz + 2.2)
        pdf.set_font("Arial", "", 9)
        pdf.set_text_color(*DARK)
        pdf.set_xy(x2 + 10, yz)
        pdf.multi_cell(larg_card - 13, 4.6, _t(p), border=0, align="L")
        yz = pdf.get_y() + 2.5

    # Não inclui
    y += h_box + 4
    nao_inclui = ["Sem piso, sem calha, sem fechamento e sem esquadrias;",
                  "Agregados e cimento para fundação por conta do contratante;",
                  "Se a fundação exceder 5 metros fica a custo do cliente;"]
    h_ni = 10 + 6.6 * len(nao_inclui)
    pdf.set_fill_color(*CREAM)
    pdf.rect(MARGIN, y, CONTENT_W, h_ni, "F")
    pdf.set_fill_color(*DARK)
    pdf.rect(MARGIN, y, 1.3, h_ni, "F")
    _texto(pdf, MARGIN + 6, y + 2.5, 60, 5, "NÃO INCLUI", "B", 8, DARK)
    yn = y + 10
    for item in nao_inclui:
        _bullet(pdf, MARGIN + 6, yn + 3.3)
        _texto(pdf, MARGIN + 10, yn, CONTENT_W - 14, 6.6, item, "", 9, DARK)
        yn += 6.6

    # ---------- Rodapé ----------
    pdf.set_draw_color(*LINE)
    pdf.set_line_width(0.3)
    pdf.line(MARGIN, 281, MARGIN + CONTENT_W, 281)
    texto_rodape = f"Orçamento gerado em {data.replace(' ', ' às ', 1)} - Válido por 10 dias"
    _texto(pdf, MARGIN, 282.5, CONTENT_W, 5, texto_rodape, "I", 8, GRAY, "C")
    pdf.set_fill_color(*GOLD)
    pdf.rect(0, 292, PAGE_W, 5, "F")

    pdf.output(filename)
    return True


# ---------------------------------------------------------------------------
# PDF a partir de um orçamento salvo no histórico (JSON), sem recalcular nada
# ---------------------------------------------------------------------------
def _moeda(valor):
    """1234.5 -> 'R$ 1.234,50'"""
    texto = f"{float(valor or 0):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_pdf_de_registro(filename, registro):
    """
    Gera o PDF de um orçamento salvo no histórico.

    registro: o dicionário carregado do JSON do histórico, no formato
              {'id': ..., 'data': 'dd/mm/aaaa hh:mm:ss', 'cliente': ..., 'dados': {...}}
    Usa os valores salvos (não recalcula), e a data original do orçamento.
    """
    d = registro.get("dados", {}) or {}
    com_nota = bool(d.get("com_nota"))
    fator = 1.125 if com_nota else 1

    def v(x):
        return round(float(x or 0) * fator, 2)

    cobertura_v = v(float(d.get("custo_cobertura") or 0) * 2)
    estrutura_v = v(float(d.get("custo_estrutura") or 0) * 2)
    complementos_v = v(float(d.get("custo_complementos") or 0) * 2)
    projeto_v = v(d.get("custo_projeto"))
    frete_v = v(d.get("frete"))

    if d.get("custo_portao") is not None:
        portao_v = v(d.get("custo_portao"))
    else:
        # Orçamentos salvos antes de o portão ser gravado: o portão é o que sobra
        # para fechar com o valor total que foi salvo.
        resto = round(float(d.get("valor_venda") or 0)
                      - (cobertura_v + estrutura_v + complementos_v + projeto_v + frete_v), 2)
        portao_v = resto if resto > 0.01 else 0

    itens = [("COBERTURA", cobertura_v),
             ("ESTRUTURA", estrutura_v),
             ("COMPLEMENTOS", complementos_v)]
    if portao_v > 0:
        itens.append(("PORTÃO", portao_v))
    itens += [("PROJETO", projeto_v), ("FRETE", frete_v)]

    total = sum(valor for _, valor in itens)

    data = str(registro.get("data", ""))[:16]  # dd/mm/aaaa hh:mm (sem os segundos)

    return gerar_pdf_orcamento(
        filename=filename,
        cliente=d.get("cliente") or registro.get("cliente", ""),
        telefone=d.get("telefone", ""),
        cidade=d.get("cidade", ""),
        data=data,
        medida=d.get("D2", ""),
        area=f"{float(d.get('D3') or 0):.2f} m²",
        telha=d.get("C15", ""),
        cobertura=d.get("C16", ""),
        com_nota="SIM" if com_nota else "NÃO",
        itens=[(nome, _moeda(valor)) for nome, valor in itens],
        total=_moeda(total),
    )