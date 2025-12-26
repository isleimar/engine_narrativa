# Configurações Globais do Projeto

# Modelo do Ollama a ser utilizado
MODELO_LLM = "qwen2.5:7b" 

# Caminhos
PASTA_PROJETOS = "PROJETOS"
PASTA_ATIVOS = f"{PASTA_PROJETOS}/_EM_ANDAMENTO"
PASTA_FINALIZADOS = f"{PASTA_PROJETOS}/_FINALIZADOS"

# Configurações de Geração
TEMPERATURA_CRIATIVA = 0.8  # Para Gênesis e Escrita
TEMPERATURA_LOGICA = 0.2    # Para Planejamento e JSON

# CONTROLE DE RECURSIVIDADE
# O script vai continuar quebrando cenas até atingir o MÍNIMO.
# Se atingir o MÁXIMO, ele para, mesmo que pudesse detalhar mais.
META_CENAS_MIN = 6   
META_CENAS_MAX = 15  

# Profundidade Hierárquica:
# 1 = Ato (Macro)
# 2 = Sequência 
# 3 = Cena (Micro)
MAX_PROFUNDIDADE_HIERARQUICA = 3