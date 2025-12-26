import os
import time
from modulos import genesis, memoria, log_system, planejador, escritor, elenco
from config import META_CENAS_MIN, META_CENAS_MAX, MAX_PROFUNDIDADE_HIERARQUICA

# --- FUNÇÕES DE UTILIDADE ---
def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def listar_projetos():
    path = "PROJETOS/_EM_ANDAMENTO"
    if not os.path.exists(path): return []
    return [f for f in os.listdir(path) if os.path.isdir(os.path.join(path, f))]

def imprimir_arvore(escaleta):
    """Mostra visualmente a estrutura atual"""
    print("\n" + "="*60)
    print(f"🌳 ESTRUTURA ATUAL ({len(escaleta)} Cenas)")
    print("="*60)
    for i, cena in enumerate(escaleta):
        # Proteção contra None se a chave não existir
        prof = cena.get('profundidade', 1)
        titulo = cena.get('titulo', 'Sem Título')
        inicio = cena.get('contexto_inicial', '')
        fim = cena.get('objetivo_final', '')
        
        indent = "  " * (prof - 1)
        print(f"{i+1:02d}. {indent}📂 {titulo} (Nível {prof})")
        # Mostra apenas um trecho para não poluir
        if inicio: print(f"{indent}   🟢 Início: {inicio[:60]}...")
        if fim:    print(f"{indent}   🔴 Fim:    {fim[:60]}...")
    print("-" * 60)

# --- FASE 1: ESTRUTURA ---
def loop_teste_estrutural(mem):
    log_system.redirecionar_log_para_projeto(mem.caminho_projeto)
    
    print("\n🏗️ FASE 1: GERAÇÃO DE ESTRUTURA RECURSIVA")
    
    # 1. Gera o Macro (Nível 1) - Tenta carregar se já existir para não gastar tokens à toa
    escaleta = mem.carregar_json("escaleta_v1_macro")
    if not escaleta:
        print("Gêstando estrutura Macro (Atos)...")
        escaleta = planejador.gerar_esboco_macro(mem)
        if not escaleta: 
            print("Erro ao gerar macro.")
            return      
        # Itera sobre cada item gerado e carimba 'profundidade = 1' na força bruta.
        for ato in escaleta:
            ato['profundidade'] = 1  
        mem.salvar_json("escaleta_v1_macro", escaleta)
    
    imprimir_arvore(escaleta)
    
    input("\n[Enter] para iniciar o refinamento recursivo...")

    # 2. Loop de Refinamento (Recursividade Controlada)
    loop_ativo = True
    while loop_ativo:
        qtd_atual = len(escaleta)
        
        # Critério de Parada 1: Atingiu o teto máximo
        if qtd_atual >= META_CENAS_MAX:
            print(f"🛑 Meta MÁXIMA de cenas atingida ({META_CENAS_MAX}). Parando.")
            break
            
        # Critério de Parada 2: Atingiu o mínimo (Opcional: continuar refinando se quiser)
        if qtd_atual >= META_CENAS_MIN:
            print(f"✅ Meta MÍNIMA atingida ({qtd_atual})...")
            # Se quiser testar o limite máximo, comente o break abaixo
            # break 
            
        # 3. Seleção do Candidato para Quebra
        index_candidato = -1
        # Pega a primeira cena que ainda pode ser quebrada (profundidade < max)
        for i, cena in enumerate(escaleta):
            if cena.get('profundidade', 1) < MAX_PROFUNDIDADE_HIERARQUICA:
                index_candidato = i
                break
        
        if index_candidato == -1:
            print("⚠️ Todas as cenas atingiram profundidade máxima (Zoom máximo).")
            break
            
        candidata = escaleta[index_candidato]
        print(f"\n🔍 Refinando Cena {index_candidato+1}: '{candidata.get('titulo')}'...")
        
        # 4. Executa a Quebra
        subcenas = planejador.quebrar_cena_em_beats(mem, candidata)
        
        if subcenas:
            # SUBSTITUIÇÃO NA LISTA
            # Remove o pai e insere os filhos no lugar
            escaleta[index_candidato : index_candidato+1] = subcenas
            print(f"✨ Sucesso! Quebrada em {len(subcenas)} partes.")
            
            # Salva parcial para não perder progresso
            mem.salvar_json("escaleta_temp", escaleta)
            time.sleep(1) 
        else:
            print("❌ Falha na quebra ou LLM recusou. Pulando esta cena.")
            # Força profundidade máxima para não tentar de novo infinitamente
            escaleta[index_candidato]['profundidade'] = MAX_PROFUNDIDADE_HIERARQUICA
            
        imprimir_arvore(escaleta)

    # Salva o resultado final
    mem.salvar_json("escaleta_final_recursiva", escaleta)
    print("\n✅ Estrutura final salva em 'escaleta_final_recursiva.json'")
    print("Agora você pode revisar esse JSON antes de mandar escrever.")

# --- FASE 2: ESCRITA (NOVO) ---
def loop_producao_final(mem):
    log_system.redirecionar_log_para_projeto(mem.caminho_projeto)
    
    print("\n" + "█"*60)
    print("✍️ MODO DE PRODUÇÃO: Arquitetura de Memória Híbrida")
    print("█"*60)

    escaleta = mem.carregar_json("escaleta_final_recursiva")
    config = mem.carregar_json("config_projeto", subpasta=".")
    
    # --- NOVIDADE: Carrega a Memória Episódica ---
    # Se não existir arquivo, começa com lista vazia
    historico_episodico = mem.carregar_json("memoria_episodica")
    if not historico_episodico: 
        historico_episodico = []
    
    if 'indice_leitura' not in config['ponteiro']:
        config['ponteiro']['indice_leitura'] = 0
    
    idx = config['ponteiro']['indice_leitura']
    total_cenas = len(escaleta)
    caminho_livro = f"{mem.caminho_projeto}/historia_final.md"

    try:
        while idx < total_cenas:
            cena_atual = escaleta[idx]
            print(f"\n📍 Cena {idx + 1}/{total_cenas}: {cena_atual['titulo']}")
            
            # 1. PREPARA A JANELA DESLIZANTE (Texto Real)
            texto_janela = ""
            if idx > 0 and os.path.exists(caminho_livro):
                with open(caminho_livro, 'r', encoding='utf-8') as f:
                    conteudo_total = f.read()
                    # Pega os últimos 1000 caracteres para manter o estilo
                    if len(conteudo_total) > 1000:
                        texto_janela = "..." + conteudo_total[-1000:]
                    else:
                        texto_janela = conteudo_total

            print(f"   🧠 Injetando memória de {len(historico_episodico)} cenas anteriores...")

            # 2. RECUPERA ELENCO RELEVANTE (NOVO)
            # Verifica se algum personagem conhecido está no resumo da ação
            roteiro_texto = f"{cena_atual['titulo']} {cena_atual['resumo_acao']}"
            fichas_elenco = elenco.recuperar_elenco_relevante(mem, roteiro_texto)
            
            if fichas_elenco:
                print(f"   👥 Elenco detectado: {fichas_elenco.replace(chr(10), ', ')}")
            
            # 3. CHAMA O ESCRITOR (Passando Janela + Histórico)
            texto_cena = escritor.escrever_cena_da_escaleta(
                mem, 
                cena_atual, 
                texto_janela, 
                historico_episodico,
                fichas_elenco)
            
            if texto_cena:
                # 3. SALVA O TEXTO NO LIVRO
                mode = 'a' if idx > 0 else 'w'
                with open(caminho_livro, mode, encoding='utf-8') as f:
                    if idx > 0: f.write("\n\n") 
                    f.write(texto_cena)
                
                print(f"   ✅ Texto gerado e salvo.")

                # 3. EXTRAI NOVOS PERSONAGENS (NOVO)
                print("   🕵️  Catalogando novos personagens...")
                novos_chars = elenco.extrair_personagens_da_cena(texto_cena)
                elenco.atualizar_banco_elenco(mem, novos_chars)
                
                # 4. GERA O RESUMO PARA A MEMÓRIA (O Segredo)
                print("   📝 Sintetizando memória de longo prazo...")
                resumo_fato = planejador.resumir_texto_cena(texto_cena)
                
                # Salva no formato "Cena X: O que aconteceu"
                entrada_memoria = f"Cena {idx+1} ({cena_atual.get('titulo', 'Sem Título')}): {resumo_fato}"
                historico_episodico.append(entrada_memoria)
                
                # Persiste a memória no disco imediatamente
                mem.salvar_json("memoria_episodica", historico_episodico)
                
                # Avança ponteiros
                idx += 1
                config['ponteiro']['indice_leitura'] = idx
                mem.salvar_json("config_projeto", config, subpasta=".")
                
                time.sleep(2)
            else:
                print("❌ Falha na geração. Tentando novamente...")
                time.sleep(5)

        print("\n🎉 LIVRO CONCLUÍDO! O texto deve estar coeso do início ao fim.")

    except KeyboardInterrupt:
        print("\n🛑 Pausado pelo usuário.")

# --- MENUS ---

def carregar_projeto():
    projetos = listar_projetos()
    if not projetos:
        print("Nenhum projeto encontrado.")
        return

    print("\n📂 PROJETOS DISPONÍVEIS:")
    for i, p in enumerate(projetos):
        print(f"{i+1}. {p}")
    
    escolha = input("\nQual projeto carregar? (Número): ")
    try:
        idx = int(escolha) - 1
        nome_pasta = projetos[idx]
        mem = memoria.GerenciadorMemoria(nome_pasta)
        
        # === MENU DE FLUXO DO PROJETO ===
        print(f"\nProjeto '{nome_pasta}' carregado.")
        print("1. 🏗️  Refinar Estrutura (Planejador)")
        print("2. ✍️  Escrever História (Escritor)")
        
        acao = input("O que deseja fazer? (1/2): ")
        
        if acao == '1':
            loop_teste_estrutural(mem)
            # Depois de estruturar, perguntamos se quer escrever
            resp = input("\nEstrutura finalizada. Ir para escrita? (s/n): ")
            if resp.lower() == 's':
                loop_producao_final(mem)
                
        elif acao == '2':
            loop_producao_final(mem)
            
        else:
            print("Opção inválida. Voltando ao menu.")
        
    except (ValueError, IndexError):
        print("Opção inválida.")

def novo_projeto():
    limpar_tela()
    print("=== ✨ NOVO PROJETO ===")
    ideia = input("Digite uma ideia, gênero ou deixe em branco:\n> ")
    if not ideia: ideia = "Surpreenda-me"

    dados_universo = genesis.gerar_universo(ideia)
    if not dados_universo:
        print("Erro no Gênesis.")
        return

    titulo_limpo = dados_universo['meta_dados']['titulo'].replace(" ", "_")
    id_projeto = f"{titulo_limpo}_{dados_universo['meta_dados']['id_interno']}"

    mem = memoria.GerenciadorMemoria()
    if mem.criar_novo_projeto(id_projeto):
        mem.salvar_json("universo", dados_universo)
        mem.salvar_json("estado_atual", {"localizacao_atual": dados_universo['mundo']['locais'][0]})

        config_proj = {
            "titulo": dados_universo['meta_dados']['titulo'],
            "status": "EM_ANDAMENTO",
            "ponteiro": {"arco": 1, "cena": 1}
        }
        mem.salvar_json("config_projeto", config_proj, subpasta=".")
        
        relatorio = genesis.gerar_relatorio_inicial(dados_universo)
        mem.salvar_texto("dossie_mundo", relatorio)
        
        with open(f"{mem.caminho_projeto}/historia_final.md", 'w', encoding='utf-8') as f:
            f.write(f"# {dados_universo['meta_dados']['titulo']}\n\n")

        print(f"\n✅ Projeto criado: {id_projeto}")
        
        mem_load = memoria.GerenciadorMemoria(id_projeto)
        
       # --- MUDANÇA AQUI ---
        # 1. Roda a Estrutura
        loop_teste_estrutural(mem_load)
        
        # 2. Pergunta se quer escrever agora
        print("\n" + "="*60)
        resp = input("🏗️ Estrutura pronta. Deseja iniciar a ESCRITA agora? (s/n): ")
        if resp.lower() == 's':
            loop_producao_final(mem_load)
        else:
            print("Ok. Quando quiser escrever, use a opção 'Carregar Projeto'.")
            
    else:
        print("❌ Projeto duplicado.")

def main():
    log_system.configurar_logger()
    while True:
        limpar_tela()
        print("\n🤖 ENGINE NARRATIVA V1.2 (TESTE DE RECURSIVIDADE)")
        print("1. Criar Novo Universo")
        print("2. Carregar Universo Existente")
        print("3. Sair")
        escolha = input("\nOpção: ")
        if escolha == '1': novo_projeto()
        elif escolha == '2': carregar_projeto()
        elif escolha == '3': break

if __name__ == "__main__":
    main()