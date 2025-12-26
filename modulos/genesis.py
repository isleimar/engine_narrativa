import json
import uuid
import logging
from .cliente_llm import enviar_prompt
from config import TEMPERATURA_CRIATIVA

def gerar_universo(ideia_inicial):
    logging.info(f"Tentando gerar universo com ideia: '{ideia_inicial}'")

    prompt = f"""
    Atue como um Arquiteto de Ficção Criativa.
    Crie a "Bíblia" de uma nova história baseada na ideia: "{ideia_inicial}".
    Se a ideia for vaga, escolha um gênero aleatório (Fantasia, Sci-Fi, Terror, Drama, Cyberpunk).

    Responda ESTRITAMENTE com este JSON preenchido (sem texto antes ou depois):
    {{
        "meta_dados": {{
            "titulo": "Título Criativo",
            "genero": "Gênero Principal",
            "tom": "Ex: Sombrio, Otimista, Melancólico",
            "resumo": "Sinopse curta em 2 frases"
        }},
        "mundo": {{
            "nome": "Nome do Mundo/Lugar",
            "descricao_sensorial": "Descrição visual e olfativa do ambiente principal",
            "regras_chave": ["Regra 1", "Regra 2"],
            "locais": ["Local A", "Local B"]
        }},
        "protagonista": {{
            "nome": "Nome",
            "arquetipo": "Ex: O Detetive Cansado",
            "objetivo_inicial": "O que ele quer agora?",
            "tracos_personalidade": ["Traço 1", "Traço 2"]
        }}
    }}
    """

    resposta_texto = enviar_prompt(prompt, json_mode=True, temperatura=TEMPERATURA_CRIATIVA)
    
    if not resposta_texto:
        logging.error("Falha: Recebemos None do cliente LLM.")
        return None

    try:
        logging.info("Tentando fazer o PARSE do JSON recebido...")
        dados = json.loads(resposta_texto)
        
        # Validação simples
        if 'meta_dados' not in dados:
            raise ValueError("JSON incompleto: falta chave 'meta_dados'")
            
        dados['meta_dados']['id_interno'] = str(uuid.uuid4())[:8]
        logging.info(f"Universo criado com sucesso: {dados['meta_dados']['titulo']}")
        return dados

    except json.JSONDecodeError as e:
        logging.error(f"❌ Erro de Sintaxe JSON: {e}")
        logging.error(f"Texto que falhou: {resposta_texto}") # Isso é crucial para ver onde a LLM errou
        return None
    except Exception as e:
        logging.error(f"❌ Erro genérico no Gênesis: {e}", exc_info=True)
        return None

def gerar_relatorio_inicial(dados_universo):
    # (Mantenha o código anterior desta função, ele não costuma dar erro)
    # Apenas adicione um log no início
    logging.info("Gerando relatório Markdown...")
    # ... resto do código igual ...
    meta = dados_universo['meta_dados']
    proto = dados_universo['protagonista']
    mundo = dados_universo['mundo']

    texto = f"""# 🪐 Dossiê do Universo: {meta['titulo']}
    
> **ID:** {meta['id_interno']}
> **Gênero:** {meta['genero']} | **Tom:** {meta['tom']}

## 📜 Sinopse
{meta['resumo']}

## 👤 Protagonista: {proto['nome']}
* **Arquétipo:** {proto['arquetipo']}
* **Personalidade:** {', '.join(proto['tracos_personalidade'])}
* **Objetivo:** {proto['objetivo_inicial']}

## 🌍 O Mundo: {mundo['nome']}
{mundo['descricao_sensorial']}

**Regras Fundamentais:**
"""
    for regra in mundo['regras_chave']:
        texto += f"* {regra}\n"
        
    return texto