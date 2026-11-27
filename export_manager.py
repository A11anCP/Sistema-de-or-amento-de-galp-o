from fpdf import FPDF
import os
from datetime import datetime
import unicodedata

class ExportManager:
    def __init__(self, calculator):
        self.calculator = calculator
        
    def format_currency(self, value):
        try:
            return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except (ValueError, TypeError):
            return "R$ 0,00"
    
    def _remover_acentos(self, texto):
        if isinstance(texto, str):
            texto = unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('ASCII')
        return texto
        
    def export_to_pdf(self, filename):
        """Exporta o orçamento para PDF"""
        try:
            from pdf_orcamento import gerar_pdf_orcamento

            entrada = self.calculator.results['ENTRADA']
            orc = self.calculator.get_orcamento_final()
            fmt = self.format_currency

            # Acréscimo da nota fiscal (se houver)
            fator = 1.125 if orc.get('com_nota') else 1

            def v(x):
                return round(x * fator, 2)

            # Monta os itens da tabela
            itens = [
                ("COBERTURA", v(orc.get('custo_cobertura', 0) * 2)),
                ("ESTRUTURA", v(orc.get('custo_estrutura', 0) * 2)),
                ("COMPLEMENTOS", v(orc.get('custo_complementos', 0) * 2)),
            ]
            if orc.get('custo_portao', 0) > 0:
                itens.append(("PORTÃO", v(orc.get('custo_portao', 0))))
            itens += [
                ("PROJETO", v(orc.get('custo_projeto', 0))),
                ("FRETE", v(orc.get('frete', 0))),
            ]

            total = sum(valor for _, valor in itens)

            # Só agora chama a função, com tudo já calculado
            gerar_pdf_orcamento(
                filename=filename,
                cliente=entrada.get('C9', ''),
                telefone=entrada.get('TELEFONE', ''),
                cidade=entrada.get('C10', ''),
                data=datetime.now().strftime('%d/%m/%Y %H:%M'),
                medida=entrada.get('D2', ''),
                area=f"{float(entrada.get('D3', 0) or 0):.2f} m²",
                telha=entrada.get('C15', ''),
                cobertura=entrada.get('C16', ''),
                com_nota=entrada.get('COM_NOTA', 'NÃO'),
                itens=[(nome, fmt(valor)) for nome, valor in itens],
                total=fmt(total),
            )
            return True
        except Exception as e:
            print(f"Erro ao exportar para PDF: {e}")
            return False
        
    def _prepare_resumo_data(self):
        """Prepara dados para o resumo"""
        orcamento = self.calculator.get_orcamento_final()
        entrada = self.calculator.results['ENTRADA']
        frete = self.calculator.results['FRETE']
        custo_concreto_info = self.calculator.get_custo_concreto_info()
        
        return {
            'Descrição': [
                'CLIENTE',
                'TELEFONE',
                'CIDADE',
                'MEDIDA DO GALPÃO', 
                'ÁREA TOTAL (m²)',
                'TIPO DE TELHA',
                'TIPO DE COBERTURA',
                'COM NOTA FISCAL',
                '---',
                'CUSTO COBERTURA',
                'CUSTO ESTRUTURA',
                'CUSTO COMPLEMENTOS',
                'CUSTO PROJETO',
                'CUSTO TOTAL MATERIAIS',
                '---',
                'CUSTO CONCRETO POR M³',
                '---',
                'DISTÂNCIA (km)',
                'TOTAL DE VIAGENS',
                'CUSTO FRETE',
                '---',
                'CUSTO TOTAL + FRETE',
                'MARGEM DE LUCRO (100%)',
                'VALOR TOTAL DO ORÇAMENTO'
            ],
            'Valor': [
                entrada.get('C9', ''),
                entrada.get('TELEFONE', ''),
                entrada.get('C10', ''),
                entrada.get('D2', ''),
                f"{entrada.get('D3', 0):.2f}",
                entrada.get('C15', ''),
                entrada.get('C16', ''),
                entrada.get('COM_NOTA', 'NÃO'),
                '',
                self.format_currency(orcamento.get('custo_cobertura', 0)),
                self.format_currency(orcamento.get('custo_estrutura', 0)),
                self.format_currency(orcamento.get('custo_complementos', 0)),
                self.format_currency(orcamento.get('custo_projeto', 0)),
                self.format_currency(orcamento.get('custo_total_materiais', 0)),
                '',
                self.format_currency(custo_concreto_info['custo_por_m3']),
                '',
                f"{frete.get('distancia', 0)}",
                f"{frete.get('total_viagens', 0)}",
                self.format_currency(orcamento.get('frete', 0)),
                '',
                self.format_currency(orcamento.get('custo_total_com_frete', 0)),
                '100%',
                self.format_currency(orcamento.get('valor_venda', 0))
            ]
        }
        
    def _prepare_detalhado_data(self):
        """Prepara dados detalhados"""
        entrada = self.calculator.results['ENTRADA']
        cobertura = self.calculator.results['COBERTURA']
        pilares = self.calculator.results['PILARES']
        calices = self.calculator.results['CALICES']
        vigas = self.calculator.results['VIGAS']
        fechamentos = self.calculator.results['FECHAMENTOS']
        laje = self.calculator.results['LAJE']
        portao = self.calculator.results['PORTAO']
        orcamento = self.calculator.get_orcamento_final()
        custo_concreto_info = self.calculator.get_custo_concreto_info()
        
        return {
            'Item': [
                'DADOS BÁSICOS',
                'Cliente',
                'Telefone', 
                'Cidade',
                'Medida',
                'Área (m²)',
                'Telha',
                'Cobertura',
                'Com Nota',
                '---',
                'COBERTURA',
                'Quantidade de Tesouras',
                'Custo Tesouras',
                'Metragem de Telha (m²)',
                'Custo Telhas',
                'Custo Terças',
                'Custo Eitão',
                'Custo Cumeeira',
                '---',
                'ESTRUTURA',
                'Quantidade de Pilares',
                'Altura dos Pilares (m)',
                'Volume Concreto Pilares (m³)',
                'Custo Pilares',
                'Custo Cálices',
                'Metragem de Vigas (m)',
                'Custo Vigas',
                '---',
                'CUSTO DO CONCRETO',
                'Valor por m³',
                '---',
                'COMPLEMENTOS',
                'Fechamento',
                'Custo Fechamentos',
                'Platibanda',
                'Custo Platibanda',
                'Laje',
                'Custo Laje',
                'Portão',
                'Custo Portão',
                '---',
                'PROJETO',
                'Incluído',
                'Custo Projeto',
                '---',
                'FRETE',
                'Distância (km)',
                'Total de Viagens',
                'Valor do Frete',
                '---',
                'RESUMO FINAL',
                'Custo Total Materiais',
                'Custo Frete',
                'Custo Total + Frete',
                'Margem de Lucro',
                'Acréscimo Nota Fiscal',
                'VALOR TOTAL'
            ],
            'Valor/Detalhes': [
                '',
                entrada.get('C9', ''),
                entrada.get('TELEFONE', ''),
                entrada.get('C10', ''),
                entrada.get('D2', ''),
                f"{entrada.get('D3', 0):.2f}",
                entrada.get('C15', ''),
                entrada.get('C16', ''),
                entrada.get('COM_NOTA', 'NÃO'),
                '',
                '',
                f"{cobertura.get('C24', 0)}",
                self.format_currency(cobertura.get('C25', 0)),
                f"{cobertura.get('C30', 0):.1f}",
                self.format_currency(cobertura.get('C31', 0)),
                self.format_currency(cobertura.get('C40', 0)),
                self.format_currency(cobertura.get('C47', 0)),
                self.format_currency(cobertura.get('C52', 0)),
                '',
                '',
                f"{pilares.get('C11', 0)}",
                f"{pilares.get('C12', 0):.1f}",
                f"{pilares.get('volume_concreto', 0):.3f}",
                self.format_currency(pilares.get('C22', 0)),
                self.format_currency(calices.get('C11', 0)),
                f"{vigas.get('C12', 0):.1f}",
                self.format_currency(vigas.get('C22', 0)),
                '',
                '',
                self.format_currency(custo_concreto_info['custo_por_m3']),
                '',
                '',
                entrada.get('C11', 'NÃO'),
                self.format_currency(fechamentos.get('C9', 0)),
                entrada.get('C17', 'NÃO'),
                self.format_currency(fechamentos.get('PLATIBANDA', 0)),
                entrada.get('C19', 'NÃO'),
                self.format_currency(laje.get('B5', 0)),
                entrada.get('C21', 'NÃO'),
                self.format_currency(portao.get('C11', 0)),
                '',
                '',
                entrada.get('C18', 'SIM'),
                self.format_currency(orcamento.get('custo_projeto', 0)),
                '',
                '',
                f"{self.calculator.results['FRETE'].get('distancia', 0)}",
                f"{self.calculator.results['FRETE'].get('total_viagens', 0)}",
                self.format_currency(self.calculator.results['FRETE'].get('valor_final', 0)),
                '',
                '',
                self.format_currency(orcamento.get('custo_total_materiais', 0)),
                self.format_currency(orcamento.get('frete', 0)),
                self.format_currency(orcamento.get('custo_total_com_frete', 0)),
                '100%',
                '8%' if orcamento.get('com_nota', False) else '0%',
                self.format_currency(orcamento.get('valor_venda', 0))
            ]
        }
        
    def _prepare_frete_data(self):
        """Prepara dados do frete"""
        frete = self.calculator.results['FRETE']
        entrada = self.calculator.results['ENTRADA']
        
        return {
            'Item': [
                'Cidade de Destino',
                'Distância (km)',
                'Valor por KM',
                '---',
                'VIAGENS POR COMPONENTE',
                'Fundação',
                'Pilares',
                'Tesouras',
                'Placas',
                'Lajes',
                'Vigas',
                '---',
                'TOTAL DE VIAGENS',
                '---',
                'CÁLCULO DO FRETE',
                'Valor Ida',
                'Valor Ida e Volta',
                'Valor Final do Frete'
            ],
            'Valor': [
                entrada.get('C10', ''),
                f"{frete.get('distancia', 0)}",
                'R$ 2,00',
                '',
                '',
                '4',
                '3',
                '2',
                '3',
                '0',
                '0',
                '',
                f"{frete.get('total_viagens', 0)}",
                '',
                '',
                self.format_currency(frete.get('valor_ida', 0)),
                self.format_currency(frete.get('valor_ida_volta', 0)),
                self.format_currency(frete.get('valor_final', 0))
            ]
        }
        
    def _prepare_materiais_data(self):
        """Prepara dados dos materiais utilizados com medidas"""
        banco_dados = self.calculator.get_banco_dados()
        entrada = self.calculator.results['ENTRADA']
        
        # Filtra materiais relevantes baseados nas escolhas
        materiais_utilizados = []
        
        # Telha selecionada
        telha_selecionada = entrada.get('C15', 'TELHA SIMPLES')
        if telha_selecionada in banco_dados:
            item = banco_dados[telha_selecionada]
            materiais_utilizados.append(['Telha', telha_selecionada, 
                                       self.format_currency(item['valor']), item['medida']])
        
        # Perfis principais
        perfis_principais = [
            'PERFIL U 75mm 2,00',
            'PERFIL U 68mm 2,00', 
            'TERÇA ENR 75mm 2,00'
        ]
        
        for perfil in perfis_principais:
            if perfil in banco_dados:
                item = banco_dados[perfil]
                materiais_utilizados.append(['Perfil', perfil, 
                                           self.format_currency(item['valor']), item['medida']])
        
        # Ferros para estrutura
        ferros = [
            'FERRO_12.5',
            'FERRO_10', 
            'FERRO_5'
        ]
        
        for ferro in ferros:
            if ferro in banco_dados:
                item = banco_dados[ferro]
                nome_ferro = ferro.replace('_', ' ').title()
                materiais_utilizados.append(['Ferro', nome_ferro, 
                                           self.format_currency(item['valor']), item['medida']])
        
        # Concreto e agregados
        concretos = [
            'CIMENTO',
            'AREIA',
            'BRITA/PÓ',
            'CONCRETO_M3'
        ]
        
        for concreto in concretos:
            if concreto in banco_dados:
                item = banco_dados[concreto]
                materiais_utilizados.append(['Concreto/Agregado', concreto, 
                                           self.format_currency(item['valor']), item['medida']])
        
        # Acessórios
        acessorios = [
            'BARRA RED 1/4 VERGA',
            'CUMEEIRA',
            'CHAPA',
            'TELA_4.2'
        ]
        
        for acessorio in acessorios:
            if acessorio in banco_dados:
                item = banco_dados[acessorio]
                materiais_utilizados.append(['Acessório', acessorio, 
                                           self.format_currency(item['valor']), item['medida']])
        
        # Cria estrutura para DataFrame com 4 colunas
        dados_materiais = {
            'Categoria': [],
            'Material': [],
            'Valor Unitário': [],
            'Medida': []
        }
        
        for categoria, material, valor, medida in materiais_utilizados:
            dados_materiais['Categoria'].append(categoria)
            dados_materiais['Material'].append(material)
            dados_materiais['Valor Unitário'].append(valor)
            dados_materiais['Medida'].append(medida)
        
        return dados_materiais