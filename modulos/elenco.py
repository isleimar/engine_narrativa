import json
import logging
from .cliente_llm import enviar_prompt

def extrair_personagens_da_cena(texto_cena):
    """
    Lê o texto e extrai fichas técnicas com IDADE e FUNÇÃO SOCIAL.
    """
    prompt = f"""
    TAREFA: Analise o texto e catalogue os personagens (exceto o protagonista).
    Para cada um, defina:
    1. Nome
    2. Idade Aproximada (Criança, Adolescente, Adulto, Idoso)
    3. Ocupação/Papel (ex: Filho, Estudante, Chefe, Vendedor)
    
    TEXTO:
    "{texto_cena[:3000]}..."
    
    SAÍDA OBRIGATÓRIA (JSON):
    [
        {{
            "nome": "João", 
            "idadeAproximada": "CRIANÇA (8 anos)",
            "ocupacaoPapel": "Estudante e Filho"
        }},
        {{
            "nome": "Sr. Carlos", 
            "idadeAproximada": "ADULTO (40s)",
            "ocupacaoPapel": "Chefe do escritório"
        }}
    ]
    """
    resposta = enviar_prompt(prompt, json_mode=True, temperatura=0.1)
    
    try:
        dados = json.loads(resposta)
        if isinstance(dados, list): return dados
        if isinstance(dados, dict):
            # Tenta encontrar a lista dentro de chaves comuns
            for chave in ['personagens', 'lista', 'elenco']:
                if chave in dados: return dados[chave]
        return []
    except:
        return []

def atualizar_banco_elenco(memoria, novos_personagens):
    """
    Mescla os novos personagens com o banco de dados existente (elenco.json).
    Agora lida com formatos variados de chaves.
    """
    elenco_atual = memoria.carregar_json("elenco")
    if not elenco_atual:
        elenco_atual = {} # Formato: {"Nome": "Descrição Completa"}

    mudou = False
    
    # Se a LLM devolveu um dict em vez de lista, tentamos corrigir
    if isinstance(novos_personagens, dict):
         # Às vezes a LLM devolve um único objeto em vez de lista
        novos_personagens = [novos_personagens] 

    if not isinstance(novos_personagens, list):
        logging.warning("⚠️ Formato de elenco inválido recebido da LLM.")
        return

    for p in novos_personagens:
        # Garante que temos um nome
        nome = p.get('nome')
        if not nome: continue
        
        # Ignora o protagonista (já está na Bíblia)
        biblia = memoria.carregar_json("universo")
        if biblia and nome.lower() in biblia['protagonista']['nome'].lower():
            continue
            
        # --- CORREÇÃO DO BUG (KeyError) ---
        # Monta a descrição independentemente das chaves que a LLM usou
        desc_final = ""
        
        if 'descricao' in p:
            # Se vier o formato antigo
            desc_final = p['descricao']
        else:
            # Se vier o formato novo (estruturado)
            idade = p.get('idadeAproximada', p.get('idade', 'Idade não definida'))
            ocupacao = p.get('ocupacaoPapel', p.get('ocupacao', 'Ocupação não definida'))
            desc_final = f"{idade}. {ocupacao}."

        # Se é novo, adiciona. 
        if nome not in elenco_atual:
            elenco_atual[nome] = desc_final
            mudou = True
            logging.info(f"👤 Novo personagem catalogado: {nome} ({desc_final})")
    
    if mudou:
        memoria.salvar_json("elenco", elenco_atual)

def recuperar_elenco_relevante(memoria, texto_roteiro):
    """
    Lê o roteiro da próxima cena e retorna as fichas APENAS dos personagens citados.
    """
    elenco = memoria.carregar_json("elenco")
    if not elenco: return ""
    
    personagens_na_cena = []
    
    # Busca simples por string
    for nome, desc in elenco.items():
        if nome in texto_roteiro:
            personagens_na_cena.append(f"- {nome}: {desc}")
            
    if not personagens_na_cena:
        return ""
        
    return "\n".join(personagens_na_cena)