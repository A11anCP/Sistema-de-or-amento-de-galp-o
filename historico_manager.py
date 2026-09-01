import json
import os
from datetime import datetime
import shutil

class HistoricoManager:
    def __init__(self):
        # Pasta onde os orçamentos serão salvos
        self.pasta_historico = "historico_orcamentos"
        
        # Cria a pasta se não existir
        if not os.path.exists(self.pasta_historico):
            os.makedirs(self.pasta_historico)
        
        # Arquivo de índice para listar os orçamentos
        self.arquivo_indice = os.path.join(self.pasta_historico, "indice.json")
        
        # Carrega ou cria o índice
        self.indice = self._carregar_indice()
    
    def _carregar_indice(self):
        """Carrega o índice de orçamentos salvos"""
        if os.path.exists(self.arquivo_indice):
            try:
                with open(self.arquivo_indice, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _salvar_indice(self):
        """Salva o índice de orçamentos"""
        with open(self.arquivo_indice, 'w', encoding='utf-8') as f:
            json.dump(self.indice, f, ensure_ascii=False, indent=2)
    
    def salvar_orcamento(self, dados_orcamento, nome_cliente=""):
        """Salva um orçamento completo"""
        try:
            # Gera um ID único baseado na data/hora
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            nome_arquivo = f"orcamento_{timestamp}.json"
            caminho_completo = os.path.join(self.pasta_historico, nome_arquivo)
            
            # Prepara os dados para salvar
            dados_completos = {
                'id': timestamp,
                'data': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                'cliente': nome_cliente or dados_orcamento.get('cliente', ''),
                'dados': dados_orcamento
            }
            
            # Salva o arquivo
            with open(caminho_completo, 'w', encoding='utf-8') as f:
                json.dump(dados_completos, f, ensure_ascii=False, indent=2)
            
            # Adiciona ao índice
            self.indice.append({
                'id': timestamp,
                'data': dados_completos['data'],
                'cliente': dados_completos['cliente'],
                'arquivo': nome_arquivo,
                'valor_total': dados_orcamento.get('valor_venda', 0)
            })
            
            self._salvar_indice()
            
            # Também salva uma cópia em PDF automaticamente
            self._salvar_pdf_auto(dados_orcamento, timestamp, nome_cliente)
            
            return True
        except Exception as e:
            print(f"Erro ao salvar orçamento: {e}")
            return False
    
    def _salvar_pdf_auto(self, dados_orcamento, timestamp, nome_cliente):
        """Salva automaticamente uma cópia em PDF do orçamento"""
        try:
            from export_manager import ExportManager
            from calculator import OrcamentoCalculator
            
            # Cria uma calculadora temporária para exportar
            calc = OrcamentoCalculator()
            
            # Preenche com os dados salvos
            for key, value in dados_orcamento.items():
                if hasattr(calc, 'set_input_value'):
                    calc.set_input_value('ENTRADA', key, value)
            
            # Cria um mock de results
            calc.results = {
                'ENTRADA': dados_orcamento,
                'COBERTURA': {},
                'PILARES': {},
                'CALICES': {},
                'FECHAMENTOS': {},
                'VIGAS': {},
                'LAJE': {},
                'PORTAO': {},
                'FRETE': {},
                'ORCAMENTO_FINAL': {
                    'custo_cobertura': dados_orcamento.get('custo_cobertura', 0),
                    'custo_estrutura': dados_orcamento.get('custo_estrutura', 0),
                    'custo_complementos': dados_orcamento.get('custo_complementos', 0),
                    'custo_projeto': dados_orcamento.get('custo_projeto', 0),
                    'frete': dados_orcamento.get('frete', 0),
                    'custo_total_com_frete': dados_orcamento.get('custo_total_com_frete', 0),
                    'valor_venda': dados_orcamento.get('valor_venda', 0)
                }
            }
            
            exporter = ExportManager(calc)
            nome_pdf = f"orcamento_{timestamp}.pdf"
            caminho_pdf = os.path.join(self.pasta_historico, nome_pdf)
            exporter.export_to_pdf(caminho_pdf)
            
        except Exception as e:
            print(f"Erro ao salvar PDF automático: {e}")
    
    def listar_orcamentos(self):
        """Retorna a lista de orçamentos salvos"""
        return self.indice
    
    def carregar_orcamento(self, orcamento_id):
        """Carrega um orçamento específico pelo ID"""
        for item in self.indice:
            if item['id'] == orcamento_id:
                caminho = os.path.join(self.pasta_historico, item['arquivo'])
                if os.path.exists(caminho):
                    with open(caminho, 'r', encoding='utf-8') as f:
                        return json.load(f)
        return None
    
    def excluir_orcamento(self, orcamento_id):
        """Exclui um orçamento pelo ID"""
        for i, item in enumerate(self.indice):
            if item['id'] == orcamento_id:
                # Remove o arquivo JSON
                caminho_json = os.path.join(self.pasta_historico, item['arquivo'])
                if os.path.exists(caminho_json):
                    os.remove(caminho_json)
                
                # Remove o PDF correspondente
                nome_pdf = item['arquivo'].replace('.json', '.pdf')
                caminho_pdf = os.path.join(self.pasta_historico, nome_pdf)
                if os.path.exists(caminho_pdf):
                    os.remove(caminho_pdf)
                
                # Remove do índice
                self.indice.pop(i)
                self._salvar_indice()
                return True
        return False