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
        try:
            # GARANTE QUE O DIRETÓRIO EXISTE
            diretorio = os.path.dirname(filename)
            if diretorio and not os.path.exists(diretorio):
                os.makedirs(diretorio)
            
            # SE O ARQUIVO EXISTIR, TENTA APAGAR
            if os.path.exists(filename):
                try:
                    os.remove(filename)
                    print(f"Arquivo antigo removido: {filename}")
                except PermissionError:
                    base, ext = os.path.splitext(filename)
                    filename = f"{base}_novo{ext}"
                    print(f"Usando nome alternativo: {filename}")
            
            pdf = FPDF()
            pdf.add_page()
            
            # ====================================================
            # ADICIONA A LOGO DA EMPRESA (Canto superior direito)
            # ====================================================
            # Tenta encontrar a logo em diferentes locais
            logo_paths = [
                "logo_empresa.png",
                "imagens/logo_empresa.png",
                "../logo_empresa.png",
                os.path.join(os.path.dirname(__file__), "logo_empresa.png"),
                os.path.join(os.path.dirname(__file__), "imagens", "logo_empresa.png"),
            ]
            
            logo_encontrada = None
            for path in logo_paths:
                if os.path.exists(path):
                    logo_encontrada = path
                    break
            
            if logo_encontrada:
                try:
                    # Posiciona a logo no canto superior direito
                    # x = 170 (direita), y = 10 (topo), largura = 30mm, altura = 30mm
                    pdf.image(logo_encontrada, x=160, y=5, w=45)
                    print(f"Logo carregada de: {logo_encontrada}")
                except Exception as e:
                    print(f"Não foi possível carregar a logo: {e}")
            else:
                print("Logo não encontrada. Gerando PDF sem logo.")
            
            # LINHA SEPARADORA APÓS O CABEÇALHO
            pdf.ln(15)
            
            # TÍTULO DO ORÇAMENTO
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(0, 10, self._remover_acentos("ORCAMENTO - GALPAO PRE-MOLDADO"), 0, 1, 'C')
            
            pdf.set_font("Arial", '', 12)
            
            # DADOS DO CLIENTE
            entrada = self.calculator.results['ENTRADA']
            pdf.cell(0, 8, self._remover_acentos(f"Cliente: {entrada.get('C9', '')}"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Telefone: {entrada.get('TELEFONE', '')}"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Cidade: {entrada.get('C10', '')}"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}"), 0, 1)
            pdf.ln(5)
            
            # DADOS DO GALPAO
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 8, self._remover_acentos("DADOS DO GALPAO:"), 0, 1)
            pdf.set_font("Arial", '', 12)
            pdf.cell(0, 8, self._remover_acentos(f"Medida: {entrada.get('D2', '')}"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Area: {entrada.get('D3', 0):.2f} m2"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Telha: {entrada.get('C15', '')}"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Cobertura: {entrada.get('C16', '')}"), 0, 1)
            pdf.cell(0, 8, self._remover_acentos(f"Com Nota: {entrada.get('COM_NOTA', 'NAO')}"), 0, 1)
            pdf.ln(5)
            
            # RESUMO DO ORCAMENTO
            orcamento = self.calculator.get_orcamento_final()
            frete = self.calculator.results['FRETE']
            
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, self._remover_acentos("RESUMO DO ORCAMENTO"), 0, 1, 'C')
            pdf.ln(5)
            
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(120, 10, self._remover_acentos("ITEM"), 1)
            pdf.cell(60, 10, self._remover_acentos("VALOR"), 1)
            pdf.ln()
            
            pdf.set_font("Arial", '', 11)
            itens = [
                (self._remover_acentos("COBERTURA"), orcamento.get('custo_cobertura', 0)),
                (self._remover_acentos("ESTRUTURA"), orcamento.get('custo_estrutura', 0)),
                (self._remover_acentos("COMPLEMENTOS"), orcamento.get('custo_complementos', 0)),
                (self._remover_acentos("PROJETO"), orcamento.get('custo_projeto', 0)),
                (self._remover_acentos("FRETE"), orcamento.get('frete', 0)),
                (self._remover_acentos("CUSTO TOTAL + FRETE"), orcamento.get('custo_total_com_frete', 0)),
                (self._remover_acentos("VALOR TOTAL DO ORCAMENTO"), orcamento.get('valor_venda', 0))
            ]
            
            for item, valor in itens:
                if "VALOR TOTAL" in item:
                    pdf.set_font("Arial", 'B', 11)
                    pdf.cell(120, 8, item, 1)
                    pdf.cell(60, 8, self.format_currency(valor), 1)
                    pdf.set_font("Arial", '', 11)
                else:
                    pdf.cell(120, 8, item, 1)
                    pdf.cell(60, 8, self.format_currency(valor), 1)
                pdf.ln()
            
            # OBSERVAÇÕES
            pdf.ln(5)
            pdf.set_font("Arial", 'I', 10)

            
            if orcamento.get('com_nota', False):
                pdf.cell(0, 6, self._remover_acentos("Inclui 12,5% para emissao de nota fiscal"), 0, 1)
            
            # CONDICOES COMERCIAIS
            pdf.ln(10)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, self._remover_acentos("CONDICOES COMERCIAIS:"), 0, 1)
            pdf.set_font("Arial", '', 10)
            
            condicoes = [
                self._remover_acentos("PAGAMENTO:"),
                self._remover_acentos("50% DE ENTRADA NA ASSINATURA DO CONTRATO;"),
                self._remover_acentos("25% NO INICIO DA OBRA;"),
                self._remover_acentos("25% NA CONCLUSAO DA OBRA;"),
                "",
                self._remover_acentos("PRAZO:"),
                self._remover_acentos("90 dias uteis apos a assinatura do contrato;"),
                self._remover_acentos("Em caso de projeto, 90 dias apos a entrega do projeto;"),
                "",
                self._remover_acentos("NAO INCLUI:"),
                self._remover_acentos("Sem piso, sem calha, sem fechamento e sem esquadrias;"),
                self._remover_acentos("Agregados e cimento para fundacao por conta do contratante;"),
                self._remover_acentos("Se a fundacao exceder 5 metros fica a custo do cliente;")
            ]
            
            for condicao in condicoes:
                if condicao in [self._remover_acentos("PAGAMENTO:"), self._remover_acentos("PRAZO:"), self._remover_acentos("NAO INCLUI:")]:
                    pdf.set_font("Arial", 'B', 10)
                    pdf.cell(0, 6, condicao, 0, 1)
                    pdf.set_font("Arial", '', 10)
                else:
                    pdf.cell(0, 6, condicao, 0, 1)
            
            # RODAPE
            pdf.ln(15)
            pdf.set_font("Arial", 'I', 8)
            pdf.cell(0, 5, self._remover_acentos(f"Orcamento gerado em {datetime.now().strftime('%d/%m/%Y as %H:%M')} - Valido por 10 dias"), 0, 1, 'C')
            
            # SALVA O PDF
            pdf.output(filename)
            
            print(f"PDF salvo com sucesso em: {os.path.abspath(filename)}")
            return True
            
        except Exception as e:
            print(f"ERRO AO EXPORTAR PDF: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # TENTA SALVAR EM UM LOCAL ALTERNATIVO
            try:
                filename_alt = f"orcamento_alternativo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                print(f"Tentando salvar como: {filename_alt}")
                pdf.output(filename_alt)
                print(f"PDF salvo como: {filename_alt}")
                return True
            except Exception as e2:
                print(f"Também falhou: {e2}")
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