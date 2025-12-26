import logging
import json # Necessário para o sanitizar
from .cliente_llm import enviar_prompt
from config import TEMPERATURA_CRIATIVA

# --- NOVA FUNÇÃO: SANITIZAÇÃO INTELIGENTE ---
def sanitizar_roteiro(roteiro_bruto, nome_correto_protagonista):
    """
    Usa a LLM (temp 0) para detectar se há nomes errados no roteiro 
    e os substitui antes da escrita começar.
    """
    # Se o nome correto já está lá, economiza token
    if nome_correto_protagonista in roteiro_bruto:
        return roteiro_bruto

    prompt = f"""
    TAREFA: Identifique o nome do personagem principal neste texto.
    TEXTO: "{roteiro_bruto}"
    PERGUNTA: Qual nome está sendo usado para o protagonista? (Responda APENAS o nome).
    """
    nome_errado = enviar_prompt(prompt, json_mode=False, temperatura=0.0)
    
    if nome_errado:
        nome_errado = nome_errado.strip().replace('"', '').replace('.', '')
        # Se achou um nome diferente do oficial, faz o replace
        if nome_errado.lower() != nome_correto_protagonista.lower() and len(nome_errado) > 2:
            logging.warning(f"🧹 Sanitização: Trocando '{nome_errado}' por '{nome_correto_protagonista}'")
            return roteiro_bruto.replace(nome_errado, nome_correto_protagonista)
            
    return roteiro_bruto

# --- FUNÇÃO PRINCIPAL DE ESCRITA ---
def escrever_cena_da_escaleta(memoria, cena_atual, texto_anterior_real=None, historico_resumos=None, contexto_elenco=None):
    logging.info(f"✍️ [ESCRITOR] Escrevendo: {cena_atual['titulo']}...")
    
    biblia = memoria.carregar_json("universo")
    nome_correto = biblia['protagonista']['nome']
    
    # 1. SANITIZAÇÃO (Correção de Nomes Automática)
    roteiro_sujo = f"{cena_atual['contexto_inicial']} {cena_atual['resumo_acao']}"
    contexto_limpo = sanitizar_roteiro(roteiro_sujo, nome_correto)

    # 2. MEMÓRIA EPISÓDICA (Camada Lógica)
    bloco_memoria = ""
    if historico_resumos and len(historico_resumos) > 0:
        fatos = "\n".join([f"- {f}" for f in historico_resumos[-10:]])
        bloco_memoria = f"=== MEMÓRIA (O QUE JÁ ACONTECEU) ===\n{fatos}"

    # 3. ELENCO (Camada de Personagens)
    bloco_elenco = ""
    if contexto_elenco:
        bloco_elenco = f"=== PERSONAGENS EM CENA ===\n{contexto_elenco}"

    # 4. JANELA DESLIZANTE & ANTI-REPETIÇÃO (O Segredo do Fluxo)
    instrucao_continuidade = "Este é o início do livro. Estabeleça o cenário."
    if texto_anterior_real:
        instrucao_continuidade = f"""
    === CENA ANTERIOR (TEXTO REAL) ===
    "{texto_anterior_real}"
    
    >>> INSTRUÇÃO CRÍTICA DE CONTINUIDADE (LEIA COM ATENÇÃO):
    O texto acima ACABOU de acontecer. O leitor já leu isso.
    1. NÃO repita a ação final. Se ela já pegou a carta, ela JÁ ESTÁ com a carta.
    2. NÃO descreva o cenário de novo se ele não mudou.
    3. Comece a nova cena "In Media Res" (No meio da ação), conectando-se à última frase acima.
    """

    prompt = f"""
    ATUE COMO UM ROMANCISTA SÊNIOR (Estilo: {biblia['meta_dados']['tom']}).
    
    === DADOS ===
    Protagonista: {nome_correto}
    Mundo: {biblia['mundo']['nome']}
    
    {bloco_elenco}
    {bloco_memoria}
    
    {instrucao_continuidade}
    
    === ROTEIRO DA NOVA CENA ===
    (Use este contexto apenas como guia do que deve acontecer AGORA. Se algo aqui já aconteceu na 'Cena Anterior', IGNORE e avance).
    Roteiro: {contexto_limpo}
    Objetivo: {cena_atual['objetivo_final']}
    
    === REGRAS DE ESCRITA ===
    - Apenas Prosa. Sem títulos ou markdown.
    - Avance a história. Não ande em círculos.
    - Use descrições sensoriais densas.

    === REGRAS DE OURO DE LÓGICA E COERÊNCIA ===
    1. RESPEITE A IDADE DOS PERSONAGENS:
       - Se a ficha diz "Criança" ou "8 anos", esse personagem NÃO PODE trabalhar, dirigir, beber ou ter diálogos de adulto complexo.
       - Crianças devem agir como crianças (brincar, estudar, depender dos pais).
    2. RESPEITE A HIERARQUIA: Um chefe manda, um empregado obedece.
    3. CONSISTÊNCIA FÍSICA: Se alguém é descrito como "manco", ele não pode correr.
    
    === AÇÃO ===
    Escreva a cena seguindo o roteiro, mas filtrando qualquer alucinação que viole as regras acima.
    """
    
    texto = enviar_prompt(prompt, json_mode=False, temperatura=TEMPERATURA_CRIATIVA)
    
    if texto:
        # Limpeza final de cabeçalhos
        linhas = texto.split('\n')
        linhas_limpas = [l for l in linhas if not l.strip().startswith('#') and "Sub-cena" not in l]
        return '\n'.join(linhas_limpas).strip()
        
    return None