import logging
import os
import sys
import shutil

# Nome do arquivo temporário na raiz antes do projeto ser definido
ARQUIVO_TEMP = "sessao_temp.log"

def configurar_logger():
    """
    Configuração inicial (antes de escolher o projeto).
    Cria um log temporário na raiz e configura o terminal.
    """
    logger = logging.getLogger()
    
    # 1. O NÍVEL RAIZ DEVE SER DEBUG [CRÍTICO]
    # Se isso fosse INFO, o FileHandler nunca receberia mensagens DEBUG.
    logger.setLevel(logging.DEBUG)
    
    # Limpa handlers antigos se houver (evita duplicação ao reiniciar)
    if logger.hasHandlers():
        logger.handlers.clear()

    # Formato padrão
    formatter = logging.Formatter('%(asctime)s - [%(levelname)s] - %(module)s - %(message)s')

    # --- HANDLER 1: TERMINAL (Apenas INFO) ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO) # Filtra para não poluir o terminal
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # --- HANDLER 2: ARQUIVO TEMPORÁRIO (DEBUG Total) ---
    # Salva na raiz do script inicialmente
    if os.path.exists(ARQUIVO_TEMP):
        os.remove(ARQUIVO_TEMP) # Limpa sessão anterior para não ficar gigante
        
    file_handler = logging.FileHandler(ARQUIVO_TEMP, mode='w', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG) # Captura tudo
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    logging.debug("=== Logger Inicializado (Arquivo Temporário) ===")

def redirecionar_log_para_projeto(caminho_projeto):
    """
    Chamado quando um projeto é carregado/criado.
    Move o conteúdo do log temporário para a pasta do projeto e redireciona o fluxo.
    """
    logger = logging.getLogger()
    
    # 1. Identificar e remover o handler de arquivo antigo (Temporário)
    handler_antigo = None
    for h in logger.handlers[:]:
        if isinstance(h, logging.FileHandler):
            handler_antigo = h
            logger.removeHandler(h) # Para de escrever nele
            h.close() # Libera o arquivo do SO
    
    # 2. Preparar caminhos
    pasta_logs = os.path.join(caminho_projeto, "logs")
    if not os.path.exists(pasta_logs):
        os.makedirs(pasta_logs)
        
    caminho_destino = os.path.join(pasta_logs, "execucao.log")
    
    # 3. Mover/Mesclar o Log Temporário para o Definitivo
    if os.path.exists(ARQUIVO_TEMP):
        try:
            # Se já existe um log no projeto (Carregar Projeto), anexamos o temp ao final dele
            if os.path.exists(caminho_destino):
                with open(ARQUIVO_TEMP, 'r', encoding='utf-8') as f_origem:
                    conteudo_temp = f_origem.read()
                
                with open(caminho_destino, 'a', encoding='utf-8') as f_dest:
                    f_dest.write("\n" + "="*40 + "\n")
                    f_dest.write(">>> CONTINUAÇÃO DA SESSÃO (REDIRECT) >>>\n")
                    f_dest.write(conteudo_temp)
                
                os.remove(ARQUIVO_TEMP) # Apaga o temp pois já copiamos
            
            # Se é um projeto novo (pasta vazia), apenas movemos o arquivo
            else:
                shutil.move(ARQUIVO_TEMP, caminho_destino)
                
        except Exception as e:
            # Se der erro no move (permissão, etc), apenas logamos no terminal
            print(f"Erro ao mover log: {e}")

    # 4. Criar o Novo Handler apontando para o arquivo dentro do projeto
    formatter = logging.Formatter('%(asctime)s - [%(levelname)s] - %(module)s - %(message)s')
    
    new_file_handler = logging.FileHandler(caminho_destino, mode='a', encoding='utf-8')
    new_file_handler.setLevel(logging.DEBUG) # Continua pegando tudo
    new_file_handler.setFormatter(formatter)
    
    logger.addHandler(new_file_handler)
    
    logging.info(f"📁 Logs movidos e redirecionados para: {caminho_destino}")