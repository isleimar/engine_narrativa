import json
import os
import shutil
from datetime import datetime
from config import PASTA_ATIVOS

class GerenciadorMemoria:
    def __init__(self, id_projeto=None):
        self.id_projeto = id_projeto
        self.caminho_projeto = f"{PASTA_ATIVOS}/{id_projeto}" if id_projeto else None

    def criar_novo_projeto(self, nome_pasta):
        """Cria a estrutura de pastas para um novo projeto."""
        self.id_projeto = nome_pasta
        self.caminho_projeto = f"{PASTA_ATIVOS}/{nome_pasta}"
        
        estrutura_interna = [
            "dados",
            "relatorios",
            "snapshots"
        ]
        
        if os.path.exists(self.caminho_projeto):
            return False # Projeto já existe
            
        os.makedirs(self.caminho_projeto)
        for sub in estrutura_interna:
            os.makedirs(f"{self.caminho_projeto}/{sub}")
            
        return True
    
    def atualizar_estado(self, chaves_novas):
        """Atualiza o estado_atual.json mesclando com os dados novos."""
        estado = self.carregar_json("estado_atual")
        if not estado: estado = {}
        
        # Mescla dicionários (Update)
        estado.update(chaves_novas)
        
        self.salvar_json("estado_atual", estado)
        return estado

    def salvar_json(self, arquivo, dados, subpasta="dados"):
        """Salva dados técnicos (Camada Máquina)."""
        caminho = f"{self.caminho_projeto}/{subpasta}/{arquivo}.json"
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)
    
    def salvar_texto(self, arquivo, texto, subpasta="relatorios"):
        """Salva relatórios legíveis (Camada Humana)."""
        caminho = f"{self.caminho_projeto}/{subpasta}/{arquivo}.md"
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(texto)

    def carregar_json(self, arquivo, subpasta="dados"):
        caminho = f"{self.caminho_projeto}/{subpasta}/{arquivo}.json"
        if os.path.exists(caminho):
            with open(caminho, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
