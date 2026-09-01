from datetime import datetime
import os
import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QBoxLayout, 
                             QTableWidget, QTableWidgetItem, QHeaderView, 
                             QLabel, QLineEdit, QComboBox, QPushButton, 
                             QVBoxLayout, QGridLayout, QGroupBox, QScrollArea, 
                             QHBoxLayout, QMessageBox, QTabWidget, QTextEdit, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtCore import QRegularExpression
from PyQt5.QtGui import QFont

class OrcamentoApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Inicializa o calculador como None para evitar erros de atributo
        self.calculator = None 
        
        # Aumenta a fonte de TODO o sistema
        self.setStyleSheet("QWidget { font-size: 10pt; }") 
        self.initUI()
        
    def format_currency(self, value):
        """Formata valor para o padrão brasileiro R$ 10.000,00"""
        try:
            return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except (ValueError, TypeError):
            return "R$ 0,00"
        
    def initUI(self):
        self.setWindowTitle('Sistema de Orçamento - Galpões Pré-Moldados')
        self.setGeometry(100, 100, 1400, 900)
        
        # Widget central com abas
        self.tabs = QTabWidget()
        
        # Cria as abas
        self.tab_entrada = self.create_entrada_tab()
        self.tab_banco_dados = self.create_banco_dados_tab()
        self.tab_resultados = self.create_resultados_tab()
        self.tab_orcamento = self.create_orcamento_tab()
        self.tab_historico = self.create_historico_tab()
        
        self.tabs.addTab(self.tab_entrada, "Dados de Entrada")
        self.tabs.addTab(self.tab_banco_dados, "Banco de Dados")
        self.tabs.addTab(self.tab_resultados, "Resultados Detalhados")
        self.tabs.addTab(self.tab_orcamento, "Orçamento Final")
        self.tabs.addTab(self.tab_historico, "Histórico")
        
        self.setCentralWidget(self.tabs)    
        
    def create_entrada_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Área de scroll para muitos campos
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        
        # Grupo: Dados Básicos
        grupo_basico = QGroupBox("Dados Básicos do Galpão")
        layout_basico = QGridLayout()
        
        self.entries = {}
        
        # Campos de entrada - AGORA VAZIOS
        campos = [
            ('Frente (m):', 'frente', ''),
            ('Lateral (m):', 'lateral', ''),
            ('Altura Livre (m):', 'altura', ''),
            ('Nome do Cliente:', 'cliente_nome', ''),
            ('Telefone:', 'telefone', ''),
            ('Cidade:', 'cidade', 'IRINEÓPOLIS'),
        ]
        
        for row, (label, key, default) in enumerate(campos):
            layout_basico.addWidget(QLabel(label), row, 0)
            if key == 'cidade':
                combo = QComboBox()
                combo.addItems([
                    'IRINEÓPOLIS', 'PORTO UNIÃO', 'UNIÃO DA VITÓRIA', 'CANOINHAS',
                    'TRÊS BARRAS', 'SÃO MATEUS DO SUL', 'BELA VISTA DO TOLDO',
                    'PAULA FREITAS', 'PAULO FRONTIN', 'RIO AZUL', 'MALLET',
                    'CRUZ MACHADO', 'PAPANDUVA', 'MATOS COSTA', 'TIMBÓ GRANDE',
                    'MAFRA', 'CALMON', 'MAJOR VIEIRA', 'SANTA CECÍLIA', 'BITURUNA'
                ])
                combo.setCurrentText(default)
                self.entries[key] = combo
                layout_basico.addWidget(combo, row, 1)
            else:
                entry = QLineEdit()
                if key == 'frente':
                    entry.setPlaceholderText('Ex: 10')
                elif key == 'lateral':
                    entry.setPlaceholderText('Ex: 20')
                elif key == 'altura':
                    entry.setPlaceholderText('Ex: 5')
                elif key == 'telefone':
                    entry.setPlaceholderText('(47) 99999-9999')
                    entry.setMaxLength(15)
                    # Apenas conecta a formatação (não precisa de validador extra)
                    entry.textChanged.connect(self.formatar_telefone)
                    
                self.entries[key] = entry
                layout_basico.addWidget(entry, row, 1)
        
        grupo_basico.setLayout(layout_basico)
        scroll_layout.addWidget(grupo_basico)
        
        # Grupo: Especificações Técnicas
        grupo_espec = QGroupBox("Especificações Técnicas")
        layout_espec = QGridLayout()
        
        # Tipo de telha
        layout_espec.addWidget(QLabel("Tipo de Telha:"), 0, 0)
        self.combo_telha = QComboBox()
        self.combo_telha.addItems([
            'TELHA SIMPLES',
            'TELHA ISOPOR E MANTA', 
            'TELHA BANDEJA',
            'TELHA SANDUICHE',
            'TELHA SIMPLES TP 25 Pintada',
            'TELHA COM ISOPOR',
            'TELHA+MANTA',
            'TELHA+EPS+PINTADA'
        ])
        layout_espec.addWidget(self.combo_telha, 0, 1)
        
        # Tipo de cobertura
        layout_espec.addWidget(QLabel("Tipo de Cobertura:"), 1, 0)
        self.combo_cobertura = QComboBox()
        self.combo_cobertura.addItems(['UMA ÁGUA', 'DUAS ÁGUAS'])
        self.combo_cobertura.setCurrentText('DUAS ÁGUAS')
        layout_espec.addWidget(self.combo_cobertura, 1, 1)
        
        # Opcionais
        layout_espec.addWidget(QLabel("Fechamento:"), 2, 0)
        self.combo_fechamento = QComboBox()
        self.combo_fechamento.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_fechamento, 2, 1)
        
        layout_espec.addWidget(QLabel("Janela:"), 4, 0)
        self.combo_janela = QComboBox()
        self.combo_janela.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_janela, 4, 1)
        
        layout_espec.addWidget(QLabel("Placas:"), 5, 0)
        self.combo_placas = QComboBox()
        self.combo_placas.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_placas, 5, 1)
        
        layout_espec.addWidget(QLabel("Platibanda:"), 6, 0)
        self.combo_platibanda = QComboBox()
        self.combo_platibanda.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_platibanda, 6, 1)
        
        layout_espec.addWidget(QLabel("Projeto:"), 7, 0)
        self.combo_projeto = QComboBox()
        self.combo_projeto.addItems(['NÃO', 'SIM'])
        self.combo_projeto.setCurrentText('SIM')
        layout_espec.addWidget(self.combo_projeto, 7, 1)
        
        layout_espec.addWidget(QLabel("Laje:"), 8, 0)
        self.combo_laje = QComboBox()
        self.combo_laje.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_laje, 8, 1)
        
        layout_espec.addWidget(QLabel("Vigas:"), 9, 0)
        self.combo_vigas = QComboBox()
        self.combo_vigas.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_vigas, 9, 1)
        
        layout_espec.addWidget(QLabel("Portão:"), 10, 0) # Apenas Portão aqui (Porta já removido)
        self.combo_portao = QComboBox()
        self.combo_portao.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_portao, 10, 1)
        
        # Com Nota Fiscal
        layout_espec.addWidget(QLabel("Com Nota Fiscal:"), 11, 0)
        self.combo_nota = QComboBox()
        self.combo_nota.addItems(['NÃO', 'SIM'])
        layout_espec.addWidget(self.combo_nota, 11, 1)
        
        grupo_espec.setLayout(layout_espec)
        scroll_layout.addWidget(grupo_espec)
        
        # Grupo: Dimensões do Portão (agora com quantidade)
        self.grupo_portao = QGroupBox("Dimensões do Portão")
        layout_portao = QGridLayout()
        
        layout_portao.addWidget(QLabel("Largura (m):"), 0, 0)
        self.entry_portao_largura = QLineEdit("5")
        layout_portao.addWidget(self.entry_portao_largura, 0, 1)
        
        layout_portao.addWidget(QLabel("Altura (m):"), 1, 0)
        self.entry_portao_altura = QLineEdit("5")
        layout_portao.addWidget(self.entry_portao_altura, 1, 1)
        
        # NOVO: Campo para quantidade de portões
        layout_portao.addWidget(QLabel("Quantidade:"), 2, 0)
        self.entry_portao_quantidade = QLineEdit("1")
        self.entry_portao_quantidade.setPlaceholderText("1")
        layout_portao.addWidget(self.entry_portao_quantidade, 2, 1)
        
        self.grupo_portao.setLayout(layout_portao)
        self.grupo_portao.setVisible(False)
        scroll_layout.addWidget(self.grupo_portao)
        
        # Conecta o sinal
        self.combo_portao.currentTextChanged.connect(self.toggle_grupo_portao)
        
        # Botões de ação
        grupo_acoes = QGroupBox("Ações")
        layout_acoes = QHBoxLayout()
        
        btn_calcular = QPushButton("Calcular Orçamento")
        btn_calcular.clicked.connect(self.calcular_orcamento)
        btn_calcular.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; }")
        
        btn_limpar = QPushButton("Limpar Campos")
        btn_limpar.clicked.connect(self.limpar_campos)
        btn_limpar.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        
        layout_acoes.addWidget(btn_calcular)
        layout_acoes.addWidget(btn_limpar)
        grupo_acoes.setLayout(layout_acoes)
        scroll_layout.addWidget(grupo_acoes)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        widget.setLayout(layout)
        return widget
    
    def formatar_telefone(self, texto):
        # Remove tudo que não for número
        numeros = ''.join(filter(str.isdigit, texto))
        
        # Aplica a máscara progressiva
        if len(numeros) <= 2:
            texto_formatado = numeros
        elif len(numeros) <= 6: # (47) 9919
            texto_formatado = f"({numeros[:2]}) {numeros[2:]}"
        elif len(numeros) <= 10: # (47) 99191-090
            texto_formatado = f"({numeros[:2]}) {numeros[2:6]}-{numeros[6:]}"
        else: # (47) 99191-0909
            texto_formatado = f"({numeros[:2]}) {numeros[2:7]}-{numeros[7:]}"
        
        # Evita loop infinito (se a string já está formatada, não altera)
        if texto != texto_formatado:
            self.entries['telefone'].setText(texto_formatado)
        
    def toggle_grupo_portao(self, texto):
        """Mostra ou oculta o grupo de dimensões do portão"""
        self.grupo_portao.setVisible(texto == 'SIM')

    def create_historico_tab(self):
            """Cria a aba de histórico de orçamentos"""
            widget = QWidget()
            layout = QVBoxLayout()
            
            # Título
            title = QLabel("HISTÓRICO DE ORÇAMENTOS")
            title.setStyleSheet("font-weight: bold; font-size: 16px; color: #2E86AB;")
            title.setAlignment(Qt.AlignCenter)
            layout.addWidget(title)
            
            # Instruções
            instrucoes = QLabel("Abaixo estão todos os orçamentos já gerados. Clique em um para visualizar ou exportar.")
            instrucoes.setStyleSheet("color: #666; font-style: italic;")
            instrucoes.setAlignment(Qt.AlignCenter)
            layout.addWidget(instrucoes)
            
            # Botões de ação
            grupo_botoes = QGroupBox("Ações")
            layout_botoes = QHBoxLayout()
            
            btn_atualizar = QPushButton("Atualizar Lista")
            btn_atualizar.clicked.connect(self.atualizar_historico)
            
            btn_visualizar = QPushButton("Visualizar Selecionado")
            btn_visualizar.clicked.connect(self.visualizar_orcamento_historico)
            btn_visualizar.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
            
            btn_exportar_pdf = QPushButton("Exportar PDF Selecionado")
            btn_exportar_pdf.clicked.connect(self.exportar_pdf_historico)
            btn_exportar_pdf.setStyleSheet("QPushButton { background-color: #2196F3; color: white; }")
            
            btn_excluir = QPushButton("Excluir Selecionado")
            btn_excluir.clicked.connect(self.excluir_orcamento_historico)
            btn_excluir.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
            
            layout_botoes.addWidget(btn_atualizar)
            layout_botoes.addWidget(btn_visualizar)
            layout_botoes.addWidget(btn_exportar_pdf)
            layout_botoes.addWidget(btn_excluir)
            grupo_botoes.setLayout(layout_botoes)
            layout.addWidget(grupo_botoes)
            
            # Tabela de orçamentos
            self.tabela_historico = QTableWidget()
            self.tabela_historico.setColumnCount(5)
            self.tabela_historico.setHorizontalHeaderLabels(["ID", "Data", "Cliente", "Valor Total", "Arquivo"])
            
            # Configurar tabela
            header = self.tabela_historico.horizontalHeader()
            header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
            header.setSectionResizeMode(2, QHeaderView.Stretch)
            header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
            header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
            
            self.tabela_historico.setSelectionBehavior(QTableWidget.SelectRows)
            self.tabela_historico.setSelectionMode(QTableWidget.SingleSelection)
            
            layout.addWidget(self.tabela_historico)
            
            # Área de detalhes do orçamento selecionado
            grupo_detalhes = QGroupBox("Detalhes do Orçamento Selecionado")
            grupo_detalhes.setStyleSheet("QGroupBox { font-weight: bold; color: #2E86AB; }")
            layout_detalhes = QVBoxLayout()
            
            self.text_detalhes = QTextEdit()
            self.text_detalhes.setReadOnly(True)
            self.text_detalhes.setMaximumHeight(200)
            layout_detalhes.addWidget(self.text_detalhes)
            
            grupo_detalhes.setLayout(layout_detalhes)
            layout.addWidget(grupo_detalhes)
            
            # Carrega o histórico ao abrir a aba
            self.atualizar_historico()
            
            # Conecta o sinal de seleção da tabela
            self.tabela_historico.itemSelectionChanged.connect(self.mostrar_detalhes_orcamento)
            
            widget.setLayout(layout)
            return widget
        
    def atualizar_historico(self):
        """Atualiza a lista de orçamentos salvos"""
        from historico_manager import HistoricoManager
        self.historico_manager = HistoricoManager()
        
        orcamentos = self.historico_manager.listar_orcamentos()
        
        self.tabela_historico.setRowCount(len(orcamentos))
        
        for row, orcamento in enumerate(orcamentos):
            self.tabela_historico.setItem(row, 0, QTableWidgetItem(orcamento.get('id', '')))
            self.tabela_historico.setItem(row, 1, QTableWidgetItem(orcamento.get('data', '')))
            self.tabela_historico.setItem(row, 2, QTableWidgetItem(orcamento.get('cliente', '')))
            
            valor = orcamento.get('valor_total', 0)
            self.tabela_historico.setItem(row, 3, QTableWidgetItem(self.format_currency(valor)))
            
            self.tabela_historico.setItem(row, 4, QTableWidgetItem(orcamento.get('arquivo', '')))
        
        # Ajusta a altura das linhas
        for row in range(self.tabela_historico.rowCount()):
            self.tabela_historico.setRowHeight(row, 30)
        
        self.statusBar().showMessage(f'Carregados {len(orcamentos)} orçamentos do histórico.')

    def mostrar_detalhes_orcamento(self):
        """Mostra os detalhes do orçamento selecionado"""
        row = self.tabela_historico.currentRow()
        if row < 0:
            return
        
        orcamento_id = self.tabela_historico.item(row, 0).text()
        dados = self.historico_manager.carregar_orcamento(orcamento_id)
        
        if dados:
            detalhes = dados.get('dados', {})
            texto = f"=== ORÇAMENTO ===\n"
            texto += f"Cliente: {dados.get('cliente', '')}\n"
            texto += f"Data: {dados.get('data', '')}\n"
            texto += f"ID: {dados.get('id', '')}\n"
            texto += "\n--- DADOS DO GALPÃO ---\n"
            texto += f"Medida: {detalhes.get('D2', '')}\n"
            texto += f"Área: {detalhes.get('D3', 0):.2f} m²\n"
            texto += f"Telha: {detalhes.get('C15', '')}\n"
            texto += f"Cobertura: {detalhes.get('C16', '')}\n"
            texto += "\n--- CUSTOS ---\n"
            texto += f"Custo Cobertura: {self.format_currency(detalhes.get('custo_cobertura', 0))}\n"
            texto += f"Custo Estrutura: {self.format_currency(detalhes.get('custo_estrutura', 0))}\n"
            texto += f"Custo Complementos: {self.format_currency(detalhes.get('custo_complementos', 0))}\n"
            texto += f"Custo Projeto: {self.format_currency(detalhes.get('custo_projeto', 0))}\n"
            texto += f"Frete: {self.format_currency(detalhes.get('frete', 0))}\n"
            texto += f"VALOR TOTAL: {self.format_currency(detalhes.get('valor_venda', 0))}\n"
            
            self.text_detalhes.setText(texto)

    def visualizar_orcamento_historico(self):
        """Carrega o orçamento selecionado para visualização"""
        row = self.tabela_historico.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um orçamento para visualizar.")
            return
        
        orcamento_id = self.tabela_historico.item(row, 0).text()
        dados = self.historico_manager.carregar_orcamento(orcamento_id)
        
        if dados:
            # Mostra os dados na aba de resultados
            self.texto_resultados.setText("=== ORÇAMENTO CARREGADO DO HISTÓRICO ===\n\n")
            self.texto_resultados.append(f"Cliente: {dados.get('cliente', '')}")
            self.texto_resultados.append(f"Data: {dados.get('data', '')}")
            self.texto_resultados.append("\n--- DADOS DO GALPÃO ---")
            detalhes = dados.get('dados', {})
            self.texto_resultados.append(f"Medida: {detalhes.get('D2', '')}")
            self.texto_resultados.append(f"Área: {detalhes.get('D3', 0):.2f} m²")
            self.texto_resultados.append(f"Telha: {detalhes.get('C15', '')}")
            self.texto_resultados.append(f"Cobertura: {detalhes.get('C16', '')}")
            self.texto_resultados.append("\n--- CUSTOS ---")
            self.texto_resultados.append(f"Custo Cobertura: {self.format_currency(detalhes.get('custo_cobertura', 0))}")
            self.texto_resultados.append(f"Custo Estrutura: {self.format_currency(detalhes.get('custo_estrutura', 0))}")
            self.texto_resultados.append(f"Custo Complementos: {self.format_currency(detalhes.get('custo_complementos', 0))}")
            self.texto_resultados.append(f"Custo Projeto: {self.format_currency(detalhes.get('custo_projeto', 0))}")
            self.texto_resultados.append(f"Frete: {self.format_currency(detalhes.get('frete', 0))}")
            self.texto_resultados.append(f"VALOR TOTAL: {self.format_currency(detalhes.get('valor_venda', 0))}")
            
            self.tabs.setCurrentIndex(2)  # Vai para a aba de resultados
            QMessageBox.information(self, "Sucesso", "Orçamento carregado com sucesso!")

    def exportar_pdf_historico(self):
        """Exporta o orçamento selecionado para PDF"""
        row = self.tabela_historico.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um orçamento para exportar.")
            return
        
        orcamento_id = self.tabela_historico.item(row, 0).text()
        dados = self.historico_manager.carregar_orcamento(orcamento_id)
        
        if dados:
            # Cria uma calculadora temporária
            from calculator import OrcamentoCalculator
            from export_manager import ExportManager
            
            calc = OrcamentoCalculator()
            for key, value in dados.get('dados', {}).items():
                if hasattr(calc, 'set_input_value'):
                    calc.set_input_value('ENTRADA', key, value)
            
            # Pede onde salvar
            from PyQt5.QtWidgets import QFileDialog
            from datetime import datetime
            
            nome_padrao = f"orcamento_{dados.get('id', '')}.pdf"
            arquivo, _ = QFileDialog.getSaveFileName(
                self,
                "Salvar PDF",
                nome_padrao,
                "PDF Files (*.pdf)"
            )
            
            if arquivo:
                if not arquivo.lower().endswith('.pdf'):
                    arquivo += '.pdf'
                
                exporter = ExportManager(calc)
                success = exporter.export_to_pdf(arquivo)
                
                if success:
                    QMessageBox.information(self, "Sucesso", f"PDF salvo com sucesso em:\n{arquivo}")

    def excluir_orcamento_historico(self):
        """Exclui o orçamento selecionado"""
        row = self.tabela_historico.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um orçamento para excluir.")
            return
        
        orcamento_id = self.tabela_historico.item(row, 0).text()
        dados = self.historico_manager.carregar_orcamento(orcamento_id)
        
        if dados:
            resposta = QMessageBox.question(
                self,
                "Confirmar Exclusão",
                f"Tem certeza que deseja excluir o orçamento de {dados.get('cliente', '')}?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if resposta == QMessageBox.Yes:
                self.historico_manager.excluir_orcamento(orcamento_id)
                self.atualizar_historico()
                QMessageBox.information(self, "Sucesso", "Orçamento excluído com sucesso!")
            
    def create_banco_dados_tab(self):
        """Cria aba para editar o banco de dados de materiais"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Título
        title = QLabel("BANCO DE DADOS - PREÇOS DE MATERIAIS")
        title.setStyleSheet("font-weight: bold; font-size: 16px; color: #2E86AB;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Instruções
        instrucoes = QLabel("Edite os valores dos materiais abaixo. Os valores serão usados nos cálculos do orçamento.")
        instrucoes.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(instrucoes)
        
        # Informação do custo do concreto
        self.label_custo_concreto = QLabel("Custo do concreto: R$ 0,00/m³")
        self.label_custo_concreto.setStyleSheet("font-weight: bold; color: #2E86AB;")
        layout.addWidget(self.label_custo_concreto)
        
        # Tabela de materiais
        self.tabela_materiais = QTableWidget()
        self.tabela_materiais.setColumnCount(3)
        self.tabela_materiais.setHorizontalHeaderLabels(["Material", "Valor Unitário (R$)", "Medida de Compra"])
        
        # Configurar tabela
        header = self.tabela_materiais.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        
        layout.addWidget(self.tabela_materiais)
        
        # Botões de ação
        grupo_botoes = QGroupBox("Ações")
        layout_botoes = QHBoxLayout()
        
        btn_carregar = QPushButton("Carregar Valores Atuais")
        btn_carregar.clicked.connect(self.carregar_banco_dados)
        
        btn_salvar = QPushButton("Salvar Alterações")
        btn_salvar.clicked.connect(self.salvar_banco_dados)
        btn_salvar.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        
        btn_restaurar = QPushButton("Restaurar Valores Padrão")
        btn_restaurar.clicked.connect(self.restaurar_banco_dados)
        btn_restaurar.setStyleSheet("QPushButton { background-color: #FF9800; color: white; }")
        
        layout_botoes.addWidget(btn_carregar)
        layout_botoes.addWidget(btn_salvar)
        layout_botoes.addWidget(btn_restaurar)
        grupo_botoes.setLayout(layout_botoes)
        layout.addWidget(grupo_botoes)
        
        # Carrega dados iniciais
        self.carregar_banco_dados()
        
        widget.setLayout(layout)
        return widget
        
    def carregar_banco_dados(self):
        """Carrega os dados do banco de dados para a tabela com 3 colunas"""
        if not self.calculator:
            from calculator import OrcamentoCalculator
            self.calculator = OrcamentoCalculator()
            
        banco_dados = self.calculator.get_banco_dados()
        
        # Atualiza informação do custo do concreto
        custo_concreto = self.calculator.get_material_value('CONCRETO_M3')
        self.label_custo_concreto.setText(f"Custo do concreto: {self.format_currency(custo_concreto)}/m³")
        
        # Ordena materiais por categoria
        categorias = {
            'Telhas': [k for k in banco_dados.keys() if 'TELHA' in k or 'CHAPA FRIZADA' in k],
            'Perfis': [k for k in banco_dados.keys() if 'PERFIL' in k],
            'Terças': [k for k in banco_dados.keys() if 'TERÇA' in k],
            'Ferros': [k for k in banco_dados.keys() if 'FERRO' in k],
            'Acessórios': [k for k in banco_dados.keys() if k in ['BARRA RED 1/4 VERGA', 'BARRA RED 5/16 VERGA', 'CUMEEIRA', 'TIRANTE', 'CHAPA', 'ESPAÇADORES', 'TELA_4.2']],
            'Concreto e Agregados': [k for k in banco_dados.keys() if k in ['CIMENTO', 'AREIA', 'BRITA/PÓ', 'ADITIVO 730 CAA SUPERPLASTIFICANTE', 'ACELERADOR (SECANTE)', 'DESMOLDANTE', 'ÁGUA', 'CONCRETO_M3']],
            'Outros': [k for k in banco_dados.keys() if k in ['PAREDE_METALICA']]
        }
        
        # Conta total de itens
        total_itens = sum(len(itens) for itens in categorias.values())
        self.tabela_materiais.setRowCount(total_itens)
        
        row = 0
        for categoria, itens in categorias.items():
            # Adiciona linha de categoria
            if itens:
                item_categoria = QTableWidgetItem(f"--- {categoria} ---")
                item_categoria.setBackground(Qt.lightGray)
                item_categoria.setFlags(Qt.ItemIsEnabled)
                self.tabela_materiais.setItem(row, 0, item_categoria)
                self.tabela_materiais.setItem(row, 1, QTableWidgetItem(""))
                self.tabela_materiais.setItem(row, 2, QTableWidgetItem(""))
                row += 1
                
                # Adiciona itens da categoria
                for material in sorted(itens):
                    item_data = banco_dados[material]
                    valor = item_data['valor']
                    medida = item_data['medida']
                    
                    item_material = QTableWidgetItem(material)
                    self.tabela_materiais.setItem(row, 0, item_material)
                    
                    item_valor = QTableWidgetItem(f"{valor:.2f}")
                    self.tabela_materiais.setItem(row, 1, item_valor)
                    
                    item_medida = QTableWidgetItem(medida)
                    self.tabela_materiais.setItem(row, 2, item_medida)
                    
                    row += 1
        
    def salvar_banco_dados(self):
        """Salva as alterações do banco de dados com a nova estrutura"""
        try:
            updates = {}
            
            for row in range(self.tabela_materiais.rowCount()):
                material_item = self.tabela_materiais.item(row, 0)
                valor_item = self.tabela_materiais.item(row, 1)
                
                if material_item and valor_item and material_item.text() and not material_item.text().startswith('---'):
                    material = material_item.text()
                    try:
                        valor = float(valor_item.text())
                        updates[material] = valor
                    except ValueError:
                        QMessageBox.warning(self, "Aviso", f"Valor inválido para {material}")
            
            if updates:
                self.calculator.update_banco_dados(updates)
                
                # Atualiza informação do custo do concreto
                custo_concreto = self.calculator.get_material_value('CONCRETO_M3')
                self.label_custo_concreto.setText(f"Custo do concreto: {self.format_currency(custo_concreto)}/m³")
                
                QMessageBox.information(self, "Sucesso", 
                                      f"Banco de dados atualizado com sucesso!\n"
                                      f"Novo custo do concreto: {self.format_currency(custo_concreto)}/m³")
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar banco de dados: {str(e)}")
            
    def restaurar_banco_dados(self):
        """Restaura os valores padrão do banco de dados"""
        resposta = QMessageBox.question(self, "Confirmar", 
                                      "Deseja restaurar os valores padrão do banco de dados?",
                                      QMessageBox.Yes | QMessageBox.No)
        
        if resposta == QMessageBox.Yes:
            from calculator import OrcamentoCalculator
            self.calculator = OrcamentoCalculator()
            self.carregar_banco_dados()
            QMessageBox.information(self, "Sucesso", "Valores padrão restaurados!")
        
    def create_resultados_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        self.texto_resultados = QTextEdit()
        self.texto_resultados.setReadOnly(True)
        self.texto_resultados.setFont(QFont("Courier", 10))
        
        layout.addWidget(QLabel("Resultados Detalhados dos Cálculos:"))
        layout.addWidget(self.texto_resultados)
        
        widget.setLayout(layout)
        return widget
        
    def create_orcamento_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Grupo do orçamento final
        grupo_orcamento = QGroupBox("ORÇAMENTO FINAL")
        grupo_orcamento.setStyleSheet("QGroupBox { font-weight: bold; color: #2E86AB; }")
        layout_orcamento = QVBoxLayout()
        
        self.labels_orcamento = {}
        
        # Campos do orçamento
        campos_orcamento = [
            ('Área do Galpão:', 'area'),
            ('Custo Cobertura:', 'custo_cobertura'),
            ('Custo Estrutura:', 'custo_estrutura'), 
            ('Custo Complementos:', 'custo_complementos'),
            ('Custo Projeto:', 'custo_projeto'),
            ('Frete:', 'frete'),
            ('Custo Total + Frete:', 'custo_total_com_frete'),
            ('VALOR TOTAL DO ORÇAMENTO:', 'valor_total')
        ]
        
        for label_text, key in campos_orcamento:
            frame = QFrame()
            frame_layout = QHBoxLayout()
            label_widget = QLabel(label_text)
            if 'TOTAL' in label_text:
                label_widget.setStyleSheet("font-weight: bold; color: #2E86AB;")
            frame_layout.addWidget(label_widget)
            
            value_label = QLabel("R$ 0,00")
            if 'TOTAL' in label_text:
                value_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #2E86AB;")
            value_label.setAlignment(Qt.AlignRight)
            frame_layout.addWidget(value_label)
            frame_layout.addStretch()
            frame.setLayout(frame_layout)
            layout_orcamento.addWidget(frame)
            
            self.labels_orcamento[key] = value_label
        
        grupo_orcamento.setLayout(layout_orcamento)
        layout.addWidget(grupo_orcamento)
        
        # Informações do frete
        grupo_frete = QGroupBox("Informações de Frete")
        layout_frete = QVBoxLayout()
        
        self.label_distancia = QLabel("Distância: 0 km")
        self.label_viagens = QLabel("Total de viagens: 0")
        self.label_valor_frete = QLabel("Valor do frete: R$ 0,00")
        
        layout_frete.addWidget(self.label_distancia)
        layout_frete.addWidget(self.label_viagens)
        layout_frete.addWidget(self.label_valor_frete)
        grupo_frete.setLayout(layout_frete)
        layout.addWidget(grupo_frete)
        
        # Observação sobre margem e nota
      
        grupo_observacao = QGroupBox("Observações")
        layout_observacao = QVBoxLayout()
        self.label_observacao = QLabel(
            "• Margem de lucro aplicada: 100% sobre o custo base + frete\n"
            "• Portão e projeto são adicionados APÓS a margem\n"
            "• Nota fiscal: 12,5% (NÃO)"
        )
        self.label_observacao.setStyleSheet("color: #666; font-style: italic;")
        layout_observacao.addWidget(self.label_observacao)
        grupo_observacao.setLayout(layout_observacao)
        layout.addWidget(grupo_observacao)
        
        # Botões de exportação
        grupo_export = QGroupBox("Exportar Orçamento")
        layout_export = QHBoxLayout()

        btn_export_pdf = QPushButton("Exportar para PDF") 
        btn_export_pdf.clicked.connect(self.exportar_pdf)
        btn_export_pdf.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-weight: bold; }")

        layout_export.addWidget(btn_export_pdf)
        layout_export.addStretch()  # Adiciona espaço extra para alinhar à esquerda
        grupo_export.setLayout(layout_export)
        layout.addWidget(grupo_export)
        
        # Condições comerciais
        grupo_condicoes = QGroupBox("Condições Comerciais")
        layout_condicoes = QVBoxLayout()
        
        condicoes_texto = """
        • PAGAMENTO:
        • 50% DE ENTRADA NA ASSINATURA DO CONTRATO;
        • 25% NO INICIO DA OBRA;
        • 25% NA CONCLUSÃO DA OBRA;
        
        • PRAZO:
        • 90 dias úteis após a assinatura do contrato;
        • Em caso de projeto, 90 dias após a entrega do projeto;
        
        Não inclui:
        • Sem piso, sem calha, sem fechamento e sem esquadrias
        • Agregados e cimento para fundação por conta do contratante
        • Se a fundação exceder 5 metros fica a custo do cliente
        """
        
        label_condicoes = QLabel(condicoes_texto)
        layout_condicoes.addWidget(label_condicoes)
        grupo_condicoes.setLayout(layout_condicoes)
        layout.addWidget(grupo_condicoes)
        
        widget.setLayout(layout)
        return widget
        
    def calcular_orcamento(self):
        try:
            # Inicializa calculadora se não existir
            if not self.calculator:
                from calculator import OrcamentoCalculator
                self.calculator = OrcamentoCalculator()
            
            # Coleta dados de entrada - com tratamento para campos vazios
            def get_float(entry, default=0):
                try:
                    return float(entry.text()) if entry.text().strip() else default
                except ValueError:
                    return default
            
            dados_entrada = {
                'D4': get_float(self.entries['frente'], 0),
                'D5': get_float(self.entries['lateral'], 0),
                'D6': get_float(self.entries['altura'], 5),  # Altura padrão 5 se vazio
                'C9': self.entries['cliente_nome'].text(),
                'C10': self.entries['cidade'].currentText(),
                'TELEFONE': self.entries['telefone'].text(),
                'C15': self.combo_telha.currentText(),
                'C16': self.combo_cobertura.currentText(),
                'C11': self.combo_fechamento.currentText(),
                'C13': self.combo_janela.currentText(),
                'C14': self.combo_placas.currentText(),
                'C17': self.combo_platibanda.currentText(),
                'C18': self.combo_projeto.currentText(),
                'C19': self.combo_laje.currentText(),
                'C20': self.combo_vigas.currentText(),
                'C21': self.combo_portao.currentText(),
                'COM_NOTA': self.combo_nota.currentText(),
                'PORTAO_LARGURA': get_float(self.entry_portao_largura, 5),
                'PORTAO_ALTURA': get_float(self.entry_portao_altura, 5),
                'PORTAO_QUANTIDADE': get_float(self.entry_portao_quantidade, 1),
            }
            
            # Valida campos obrigatórios
            if dados_entrada['D4'] <= 0 or dados_entrada['D5'] <= 0:
                QMessageBox.warning(self, "Aviso", "Preencha a frente e lateral do galpão!")
                return
            
            # Define valores na calculadora
            for cell, value in dados_entrada.items():
                self.calculator.set_input_value('ENTRADA', cell, value)
            
            # Executa cálculos
            self.calculator.calculate_all()
            
            # Atualiza resultados
            self.atualizar_resultados()
            self.atualizar_orcamento_final()
            self.atualizar_info_frete()
            
            # Muda para aba de resultados
            self.tabs.setCurrentIndex(2)
            
            # Após calcular, salva no histórico
            if self.calculator:
                orcamento = self.calculator.get_orcamento_final()
                entrada = self.calculator.results['ENTRADA']
                
                # Prepara dados para salvar
                dados_para_salvar = {
                    'cliente': entrada.get('C9', ''),
                    'D2': entrada.get('D2', ''),
                    'D3': entrada.get('D3', 0),
                    'C15': entrada.get('C15', ''),
                    'C16': entrada.get('C16', ''),
                    'custo_cobertura': orcamento.get('custo_cobertura', 0),
                    'custo_estrutura': orcamento.get('custo_estrutura', 0),
                    'custo_complementos': orcamento.get('custo_complementos', 0),
                    'custo_projeto': orcamento.get('custo_projeto', 0),
                    'frete': orcamento.get('frete', 0),
                    'custo_total_com_frete': orcamento.get('custo_total_com_frete', 0),
                    'valor_venda': orcamento.get('valor_venda', 0),
                    'com_nota': orcamento.get('com_nota', False)
                }
                
                from historico_manager import HistoricoManager
                historico = HistoricoManager()
                historico.salvar_orcamento(dados_para_salvar, entrada.get('C9', ''))
                
                self.statusBar().showMessage('Orçamento calculado e salvo no histórico com sucesso!')
            
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao calcular orçamento: {str(e)}")
            
    def atualizar_resultados(self):
        if not self.calculator:
            return
            
        resultado_texto = "=== RESULTADOS DETALHADOS ===\n\n"
        
        # Dados básicos
        entrada = self.calculator.results['ENTRADA']
        resultado_texto += f"DADOS BÁSICOS:\n"
        resultado_texto += f"Cliente: {entrada.get('C9', '')}\n"
        resultado_texto += f"Telefone: {entrada.get('TELEFONE', '')}\n"
        resultado_texto += f"Cidade: {entrada.get('C10', '')}\n"
        resultado_texto += f"Medida: {entrada.get('D2', '')}\n"
        resultado_texto += f"Área: {entrada.get('D3', 0):.2f} m²\n"
        resultado_texto += f"Telha: {entrada.get('C15', '')}\n"
        resultado_texto += f"Cobertura: {entrada.get('C16', '')}\n"
        resultado_texto += f"Com Nota: {entrada.get('COM_NOTA', 'NÃO')}\n\n"
        
        # Cobertura
        cobertura = self.calculator.results['COBERTURA']
        resultado_texto += f"COBERTURA:\n"
        resultado_texto += f"Quantidade de Tesouras: {cobertura.get('C24', 0)}\n"
        resultado_texto += f"Custo Tesouras: {self.format_currency(cobertura.get('C25', 0))}\n"
        resultado_texto += f"Metragem de Telha: {cobertura.get('C30', 0):.1f} m²\n"
        resultado_texto += f"Custo Telhas: {self.format_currency(cobertura.get('C31', 0))}\n"
        resultado_texto += f"Custo Terças: {self.format_currency(cobertura.get('C40', 0))}\n"
        resultado_texto += f"Custo Eitão: {self.format_currency(cobertura.get('C47', 0))}\n"
        resultado_texto += f"Custo Cumeeira: {self.format_currency(cobertura.get('C52', 0))}\n"
        
        # Estrutura
        pilares = self.calculator.results['PILARES']
        vigas = self.calculator.results['VIGAS']
        calices = self.calculator.results['CALICES']
        resultado_texto += f"ESTRUTURA:\n"
        resultado_texto += f"Quantidade de Pilares: {pilares.get('C11', 0)}\n"
        resultado_texto += f"Altura dos Pilares: {pilares.get('C12', 0):.1f} m\n"
        resultado_texto += f"Volume de Concreto Pilares: {pilares.get('volume_concreto', 0):.2f} m³\n"
        resultado_texto += f"Custo Pilares: {self.format_currency(pilares.get('C22', 0))}\n"
        resultado_texto += f"Custo Cálices: {self.format_currency(calices.get('C11', 0))}\n"
        resultado_texto += f"Metragem de Vigas: {vigas.get('C12', 0):.1f} m\n"
        resultado_texto += f"Custo Vigas: {self.format_currency(vigas.get('C22', 0))}\n\n"
        
        # Complementos
        fechamentos = self.calculator.results['FECHAMENTOS']
        laje = self.calculator.results['LAJE']
        portao = self.calculator.results['PORTAO']
        resultado_texto += f"COMPLEMENTOS:\n"
        resultado_texto += f"Fechamento: {entrada.get('C11', 'NÃO')} - {self.format_currency(fechamentos.get('C9', 0))}\n"
        resultado_texto += f"Platibanda: {entrada.get('C17', 'NÃO')} - {self.format_currency(fechamentos.get('PLATIBANDA', 0))}\n"
        resultado_texto += f"Laje: {entrada.get('C19', 'NÃO')} - {self.format_currency(laje.get('B5', 0))}\n"
        resultado_texto += f"Portão: {entrada.get('C21', 'NÃO')} - {self.format_currency(portao.get('C11', 0))}\n\n"
        
        # Projeto
        orcamento_final = self.calculator.get_orcamento_final()
        resultado_texto += f"PROJETO:\n"
        resultado_texto += f"Incluído: {entrada.get('C18', 'SIM')} - {self.format_currency(orcamento_final.get('custo_projeto', 0))}\n\n"
        
        # Frete
        frete = self.calculator.results['FRETE']
        resultado_texto += f"FRETE:\n"
        resultado_texto += f"Distância: {frete.get('distancia', 0)} km\n"
        resultado_texto += f"Total de viagens: {frete.get('total_viagens', 0)}\n"
        resultado_texto += f"Valor do frete: {self.format_currency(frete.get('valor_final', 0))}\n\n"
        
        # Custo do concreto
        custo_concreto_info = self.calculator.get_custo_concreto_info()
        resultado_texto += f"CUSTO DO CONCRETO:\n"
        resultado_texto += f"Valor por m³: {self.format_currency(custo_concreto_info['custo_por_m3'])}\n\n"
        
        # Margem de lucro
        resultado_texto += f"RESUMO FINAL:\n"
        resultado_texto += f"Custo Total Materiais: {self.format_currency(orcamento_final.get('custo_total_materiais', 0))}\n"
        resultado_texto += f"Frete: {self.format_currency(orcamento_final.get('frete', 0))}\n"
        resultado_texto += f"Custo Total + Frete: {self.format_currency(orcamento_final.get('custo_total_com_frete', 0))}\n"
        resultado_texto += f"Margem aplicada: 100%\n"
        if orcamento_final.get('com_nota', False):
            resultado_texto += f"Acréscimo Nota Fiscal: 8%\n"
        resultado_texto += f"VALOR FINAL: {self.format_currency(orcamento_final.get('valor_venda', 0))}\n"
        
        self.texto_resultados.setText(resultado_texto)
        
    def atualizar_orcamento_final(self):
        """Atualiza os labels do orçamento final"""
        if not self.calculator:
            return
            
        orcamento = self.calculator.get_orcamento_final()
        entrada = self.calculator.results['ENTRADA']
        
        self.labels_orcamento['area'].setText(f"{entrada.get('D3', 0):.2f} m²")
        self.labels_orcamento['custo_cobertura'].setText(self.format_currency(orcamento.get('custo_cobertura', 0)))
        self.labels_orcamento['custo_estrutura'].setText(self.format_currency(orcamento.get('custo_estrutura', 0)))
        self.labels_orcamento['custo_complementos'].setText(self.format_currency(orcamento.get('custo_complementos', 0)))
        self.labels_orcamento['custo_projeto'].setText(self.format_currency(orcamento.get('custo_projeto', 0)))
        self.labels_orcamento['frete'].setText(self.format_currency(orcamento.get('frete', 0)))
        self.labels_orcamento['custo_total_com_frete'].setText(self.format_currency(orcamento.get('custo_base', 0) + orcamento.get('frete', 0)))
        self.labels_orcamento['valor_total'].setText(self.format_currency(orcamento.get('valor_venda', 0)))
        
        nota_texto = "SIM (12,5%)" if orcamento.get('com_nota', False) else "NÃO"
        self.label_observacao.setText(
            f"• Margem de lucro aplicada: 100% sobre o custo base + frete\n"
            f"• Portão: {self.format_currency(orcamento.get('custo_portao', 0))} (adicionado após margem)\n"
            f"• Projeto: {self.format_currency(orcamento.get('custo_projeto', 0))} (adicionado após margem)\n"
            f"• Nota fiscal: {nota_texto}"
        )
    def atualizar_info_frete(self):
        if not self.calculator:
            return
            
        frete = self.calculator.results['FRETE']
        self.label_distancia.setText(f"Distância: {frete.get('distancia', 0)} km")
        self.label_viagens.setText(f"Total de viagens: {frete.get('total_viagens', 0)}")
        self.label_valor_frete.setText(f"Valor do frete: {self.format_currency(frete.get('valor_final', 0))}")
            
    def exportar_excel(self):
        try:
            from export_manager import ExportManager
            exporter = ExportManager(self.calculator)
            success = exporter.export_to_excel("orcamento_exportado.xlsx")
            if success:
                QMessageBox.information(self, "Sucesso", "Orçamento exportado para Excel com sucesso!")
            else:
                QMessageBox.warning(self, "Aviso", "Erro ao exportar para Excel. Verifique se o arquivo não está aberto.")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar para Excel: {str(e)}")
            
    def exportar_pdf(self):
        """Exporta o orçamento para PDF com diálogo para salvar"""
        try:
            from export_manager import ExportManager
            from PyQt5.QtWidgets import QFileDialog
            from datetime import datetime
            
            # Verifica se há dados para exportar
            if not self.calculator or not self.calculator.results:
                QMessageBox.warning(self, "Aviso", "Nenhum orçamento calculado para exportar.")
                return
            
            # Pede ao usuário onde salvar o arquivo
            data_hora = datetime.now().strftime('%Y%m%d_%H%M%S')
            nome_padrao = f"orcamento_{data_hora}.pdf"
            
            arquivo, _ = QFileDialog.getSaveFileName(
                self,
                "Salvar Orçamento em PDF",
                nome_padrao,
                "PDF Files (*.pdf)"
            )
            
            if not arquivo:
                return  # Usuário cancelou
            
            # Se o arquivo não tiver extensão .pdf, adiciona
            if not arquivo.lower().endswith('.pdf'):
                arquivo += '.pdf'
            
            exporter = ExportManager(self.calculator)
            success = exporter.export_to_pdf(arquivo)
            
            if success:
                QMessageBox.information(
                    self, 
                    "Sucesso", 
                    f"Orçamento exportado para PDF com sucesso!\n\nArquivo salvo em:\n{arquivo}"
                )
            else:
                QMessageBox.warning(
                    self, 
                    "Aviso", 
                    "Erro ao exportar para PDF.\nVerifique se o arquivo não está aberto e tente novamente."
                )
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar para PDF:\n{str(e)}")
            import traceback
            traceback.print_exc()
            
    def limpar_campos(self):
        """Limpa todos os campos de entrada"""
        try:
            # Limpa campos de entrada
            for key, entry in self.entries.items():
                if isinstance(entry, QLineEdit):
                    entry.clear()
                elif isinstance(entry, QComboBox) and key == 'cidade':
                    entry.setCurrentText('IRINEÓPOLIS')
            
            # Reseta comboboxes
            self.combo_telha.setCurrentIndex(0)
            self.combo_cobertura.setCurrentIndex(1)
            self.combo_fechamento.setCurrentIndex(0)
            self.combo_janela.setCurrentIndex(0)
            self.combo_placas.setCurrentIndex(0)
            self.combo_platibanda.setCurrentIndex(0)
            self.combo_projeto.setCurrentIndex(1)
            self.combo_laje.setCurrentIndex(0)
            self.combo_vigas.setCurrentIndex(0)
            self.combo_portao.setCurrentIndex(0)
            self.combo_nota.setCurrentIndex(0)
            
            # Limpa campos do portão
            self.entry_portao_largura.setText("5")
            self.entry_portao_altura.setText("5")
            self.entry_portao_quantidade.setText("1")
            self.grupo_portao.setVisible(False)
            
            # Limpa resultados
            self.texto_resultados.clear()
            for label in self.labels_orcamento.values():
                label.setText("R$ 0,00")
                
            self.label_distancia.setText("Distância: 0 km")
            self.label_viagens.setText("Total de viagens: 0")
            self.label_valor_frete.setText("Valor do frete: R$ 0,00")
            
            self.label_observacao.setText("• Margem de lucro aplicada: 100% sobre o custo total + frete\n• Nota fiscal: NÃO")
                
            self.statusBar().showMessage('Campos limpos com sucesso!')
            
        except Exception as e:
            QMessageBox.warning(self, "Aviso", f"Erro ao limpar campos: {str(e)}")