import json
import logging
from .cliente_llm import enviar_prompt
from config import TEMPERATURA_LOGICA

def garantir_integridade_cena(cena):
    """
    Garante que o dicionário da cena tenha todas as chaves necessárias.
    Se faltar alguma, preenche com valores padrão.
    """
    if not isinstance(cena, dict):
        return {
            "titulo": "Erro de Formato",
            "contexto_inicial": "Dados inválidos.",
            "objetivo_final": "Recuperar fluxo.",
            "resumo_acao": "A IA gerou um formato inválido aqui.",
            "profundidade": 1
        }
        
    defaults = {
        "titulo": "Cena Sem Título",
        "contexto_inicial": "Início indefinido.",
        "objetivo_final": "Fim indefinido.",
        "resumo_acao": "Ação indefinida.",
        "profundidade": 1
    }
    
    for chave, valor_padrao in defaults.items():
        if chave not in cena or not cena[chave]:
            cena[chave] = valor_padrao
            
    return cena

def normalizar_resposta_lista(dados_brutos):
    """
    Algoritmo de Busca Cega:
    Não depende de nomes de chaves. Procura recursivamente por qualquer LISTA
    dentro do JSON. Se achar uma lista de dicionários, assume que é a escaleta.
    """
    try:
        if isinstance(dados_brutos, str):
            dados = json.loads(dados_brutos)
        else:
            dados = dados_brutos
    except json.JSONDecodeError:
        return []

    # CASO 1: O JSON já é uma lista pura (O cenário ideal)
    if isinstance(dados, list):
        return [garantir_integridade_cena(item) for item in dados]

    # CASO 2: É um dicionário. Vamos caçar a lista lá dentro.
    if isinstance(dados, dict):
        # Estratégia 1: Varredura profunda por valores
        # Verifica TODOS os valores do dicionário
        for chave, valor in dados.items():
            if isinstance(valor, list):
                # Achamos uma lista! Vamos ver se ela não é vazia ou de strings simples
                if len(valor) > 0 and isinstance(valor[0], dict):
                    # BINGO: É uma lista de objetos (cenas)
                    return [garantir_integridade_cena(item) for item in valor]
                
                # Se for lista vazia, aceitamos também
                if len(valor) == 0:
                    return []

        # Estratégia 2: Se não achou nenhuma lista dentro,
        # assume que o próprio dicionário é uma cena única (ex: nó raiz)
        return [garantir_integridade_cena(dados)]
    return []

def gerar_esboco_macro(memoria):
    """Gera apenas os grandes Atos (ex: 3 ou 4 partes) com estados definidos."""
    logging.info("🏗️ [PLANEJADOR] Gerando Esboço Macro (Atos)...")
    
    biblia = memoria.carregar_json("universo")
    
    prompt = f"""
    Atue como Arquiteto de Histórias.
    Crie a estrutura de ALTO NÍVEL (Atos) para a história: "{biblia['meta_dados']['titulo']}".
    Resumo: {biblia['meta_dados']['resumo']}
    
    REQUISITO: Crie entre 3 e 4 Grandes Atos SEQUENCIAIS.
    
    FORMATO JSON OBRIGATÓRIO (Lista de Objetos):
    [
        {{
            "titulo": "Ato 1: Título",
            "contexto_inicial": "Situação no inicio do ato",
            "objetivo_final": "Situação no fim do ato",
            "resumo_acao": "O que acontece",
            "profundidade": 1
        }}
    ]
    """
    resposta = enviar_prompt(prompt, json_mode=True, temperatura=TEMPERATURA_LOGICA)
    return normalizar_resposta_lista(resposta) if resposta else []

def quebrar_cena_em_beats(memoria, cena_pai):
    """
    Pega uma cena e a divide em sub-cenas, com TRAVA DE ANCORAGEM FINAL.
    """
    # 1. Carrega dados e garante integridade
    cena_pai = garantir_integridade_cena(cena_pai)
    biblia = memoria.carregar_json("universo")
    
    nome_protag = biblia['protagonista']['nome']
    
    logging.info(f"🔨 [PLANEJADOR] Quebrando: {cena_pai['titulo']}...")
    
    prompt = f"""
    ATUE COMO UM ESTRUTURISTA DE ROTEIRO FOCADO EM RITMO (PACING).
    
    CONTEXTO GLOBAL:
    Protagonista: {nome_protag}
    História Geral: {biblia['meta_dados']['resumo']}
    
    === A CENA PAI (O BLOCO QUE VAMOS DIVIDIR) ===
    Título: {cena_pai['titulo']}
    📍 ONDE COMEÇA (Ponto A): {cena_pai['contexto_inicial']}
    🏁 ONDE TERMINA (Ponto B): {cena_pai['objetivo_final']}
    📜 O QUE ACONTECE NO MEIO: {cena_pai['resumo_acao']}
    
    === SUA MISSÃO ===
    Divida esta cena PAI em 2 ou 3 "Beats" (Momentos Menores).
    
    ⚠️ REGRAS DE OURO DE CONTINUIDADE (LEIA COM ATENÇÃO):
    1. NÃO RESOLVA A HISTÓRIA INTEIRA. Você está apenas detalhando este trecho específico.
    2. ANCORAGEM INICIAL: O Beat 1 deve começar EXATAMENTE no Ponto A.
    3. ANCORAGEM FINAL: O Último Beat deve terminar EXATAMENTE no Ponto B (Não vá além, não resolva problemas futuros).
    4. NÃO CRIE REDENÇÃO IMEDIATA. Se a cena pai é triste, os beats devem ser tristes. Mantenha o tom.
    
    SAÍDA JSON (Lista de Beats):
    [
        {{
            "titulo": "Beat 1: O Incidente Inicial",
            "contexto_inicial": "Cópia exata ou detalhamento do Ponto A",
            "objetivo_final": "Um passo em direção ao meio",
            "resumo_acao": "Ação detalhada...",
            "profundidade": {cena_pai.get('profundidade', 1) + 1}
        }},
        {{
            "titulo": "Beat 2: A Complicação",
            "contexto_inicial": "Consequência imediata do Beat 1",
            "objetivo_final": "Prepara o terreno para o final da cena pai",
            "resumo_acao": "..."
        }},
        {{
            "titulo": "Beat 3: O Desfecho deste Trecho",
            "contexto_inicial": "Consequência do Beat 2",
            "objetivo_final": "TEM QUE SER IGUAL AO PONTO B (Fim da Cena Pai)",
            "resumo_acao": "Conclui apenas este capítulo, deixando gancho para o próximo."
        }}
    ]
    """
    resposta = enviar_prompt(prompt, json_mode=True, temperatura=TEMPERATURA_LOGICA)
    
    subcenas = normalizar_resposta_lista(resposta)
    
    if not subcenas: return None

    # === TRAVA DE CÓDIGO (SEGURANÇA MÁXIMA) ===
    # Forçamos matematicamente que as pontas se unam.
    
    # 1. A primeira subcena herda o contexto inicial do pai (se estiver vago)
    if not subcenas[0]['contexto_inicial'] or len(subcenas[0]['contexto_inicial']) < 10:
        subcenas[0]['contexto_inicial'] = cena_pai['contexto_inicial']

    # 2. A última subcena herda o objetivo final do pai (CRUCIAL PARA SUA CORREÇÃO)
    # Isso impede que a IA invente um final diferente. O destino é imutável.
    subcenas[-1]['objetivo_final'] = cena_pai['objetivo_final']
    
    return subcenas

def resumir_texto_cena(texto_literario):
    """
    Transforma prosa densa em um fato lógico simples para a Memória Episódica.
    """
    # Proteção para não gastar tokens demais se o texto for gigante
    corte_texto = texto_literario[:3000] 
    
    prompt = f"""
    TAREFA: Resumir o texto literário abaixo em APENAS UMA FRASE objetiva e lógica.
    Ignore descrições poéticas. Foque na ação concreta, mudanças de estado e decisões tomadas.
    
    TEXTO:
    "{corte_texto}..."
    
    RESUMO (1 Frase):
    """
    
    # Temperatura baixa (0.1) para garantir precisão e zero criatividade no resumo
    resumo = enviar_prompt(prompt, json_mode=False, temperatura=0.1)
    return resumo.strip() if resumo else "A cena ocorreu sem grandes eventos registrados."
