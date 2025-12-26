import ollama
import logging
from config import MODELO_LLM

def enviar_prompt(prompt, json_mode=False, temperatura=0.7):
    """
    Envia prompt para LLM com log detalhado de entrada e saída.
    """
    logging.info(f"--- INICIANDO REQUISIÇÃO LLM ({MODELO_LLM}) ---")
    logging.debug(f"Modo JSON: {json_mode} | Temperatura: {temperatura}")
    logging.debug(f"PROMPT ENVIADO:\n{prompt[:500]}...") # Loga os primeiros 500 chars para não poluir demais

    try:
        options = {
            'temperature': temperatura,
            'num_ctx': 4096
        }
        
        formato = 'json' if json_mode else ''
        
        logging.info("Enviando para o Ollama... aguardando resposta.")
        
        response = ollama.chat(
            model=MODELO_LLM,
            messages=[{'role': 'user', 'content': prompt}],
            format=formato,
            options=options
        )
        
        conteudo = response['message']['content']
        
        if not conteudo:
            logging.error("❌ O Ollama retornou uma resposta VAZIA.")
            return None

        logging.info("✅ Resposta recebida com sucesso.")
        logging.debug(f"CONTEÚDO RECEBIDO (Raw):\n{conteudo}")
        
        return conteudo
    
    except ollama.ResponseError as e:
        logging.error(f"❌ Erro de Resposta do Ollama: {e.error}")
        return None
    except Exception as e:
        logging.critical(f"❌ Erro Crítico de Conexão/Execução: {e}", exc_info=True)
        return None