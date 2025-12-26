def processar_reacao(personagem, evento, relacionamentos):
    """
    Não escreve o texto. Apenas decide COMO o personagem se sente.
    
    Entrada: Dados do Personagem, O Evento (ex: "Foi insultado").
    Saída: Instrução de atuação (ex: "Segurar o choro").
    """
    
    # Lógica Simples (MVP): Concatena traços
    tracos = ", ".join(personagem.get('personalidade_base', []))
    
    instrucao_atuacao = f"""
    O personagem {personagem.get('nome')} tem os traços: [{tracos}].
    Diante do evento "{evento}", ele deve reagir de acordo com esses traços.
    Se houver conflito interno, priorize a falha humana.
    """
    
    # Futuramente: Aqui entra o cálculo da "Pilha de Emoções"
    
    return instrucao_atuacao