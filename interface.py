import streamlit as st
import pandas as pd
from gemini_rh import AnalistaRHCompleto
import time

st.set_page_config(page_title="Sistema RH Inteligente", page_icon="icon.png", layout="wide")

st.title("Sistema de Análise RH")
st.markdown("Análise automática de currículos")

@st.cache_resource
def carregar_analista():
    return AnalistaRHCompleto()

analista = carregar_analista()

aba1, aba2 = st.tabs(["Análise Individual", "Análise de Candidatos"])

with aba1:
    st.header("Análise Individual de Candidato")
    
    col1, col2 = st.columns(2)
    
    with col1:
        vaga_texto = st.text_area("Descrição da Vaga:", height=150, placeholder="Ex: Desenvolvedor Python...")
    
    with col2:
        curriculo_texto = st.text_area("Currículo do Candidato:", height=150, placeholder="Cole o currículo aqui...")
    
    if st.button("Analisar Candidato", type="primary"):
        if vaga_texto and curriculo_texto:
            with st.spinner("Analisando..."):
                resultado = analista.analisar_candidato(curriculo_texto, vaga_texto)
                time.sleep(1)
            
            st.success("Análise concluída!")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Score", f"{resultado['score']}/100")
                st.subheader("Hard Skills")
                for skill in resultado['pontos_fortes']:
                    skill_limpo = skill.replace('-', ' ').title()
                    st.success(f"{skill_limpo}")
            
            with col2:
                st.subheader("Soft Skills")
                soft_skills = resultado.get('soft_skills_detectadas', {})
                if soft_skills:
                    nomes_amigaveis = {'comunicacao': 'Comunicação','trabalho_equipe': 'Trabalho em Equipe', 'lideranca': 'Liderança','resolucao_problemas': 'Resolução de Problemas'}
                    
                    for skill, dados in soft_skills.items():
                        nome_exibir = nomes_amigaveis.get(skill, skill)
                        nivel = dados.get('nivel', 'básico')
                        st.info(f"{nome_exibir} ({nivel})")
                else:
                    st.write("Nenhuma detectada")
                
                st.subheader("Recomendação")
                st.write(resultado['recomendacao'])
            
            with col3:
                st.subheader("Melhorias")
                for ponto in resultado['pontos_fracos']:
                    ponto_limpo = ponto.replace('-', ' ').replace('Aprender', '')
                    st.warning(f"{ponto_limpo.strip()}")
                
                st.subheader("Compatibilidade")
                st.write(resultado['compatibilidade'])

with aba2:
    st.header("Análise de Candidatos")
    
    vaga_ranking = st.text_area("Descrição da Vaga para Ranking:", height=100, key="vaga_ranking")
    st.subheader("Adicionar Candidatos")
    
    if 'candidatos_lista' not in st.session_state:
        st.session_state.candidatos_lista = []
    
    if 'nome_candidato' not in st.session_state:
        st.session_state.nome_candidato = ""
    if 'curriculo_candidato' not in st.session_state:
        st.session_state.curriculo_candidato = ""
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        nome_candidato = st.text_input("Nome do Candidato:", key="nome_cand", value=st.session_state.nome_candidato)
    
    with col2:
        curriculo_candidato = st.text_area("Currículo:", height=80, key="curriculo_cand", value=st.session_state.curriculo_candidato)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Adicionar Candidato", use_container_width=True, type="primary"):
            if nome_candidato and curriculo_candidato:
                st.session_state.candidatos_lista.append({'nome': nome_candidato, 'curriculo': curriculo_candidato })
                st.success(f"{nome_candidato} adicionado!")
                
                st.session_state.nome_candidato = ""
                st.session_state.curriculo_candidato = ""
                st.rerun()
            else:
                st.error("Preencha nome e Currículo")
    
    with col2:
        if st.session_state.candidatos_lista:
            if st.button("Limpar Todos", type="secondary", use_container_width=True):
                st.session_state.candidatos_lista = []
                st.session_state.nome_candidato = ""
                st.session_state.curriculo_candidato = ""
                st.rerun()
    
    if st.session_state.candidatos_lista:
        st.subheader(f"{len(st.session_state.candidatos_lista)} Candidatos na Lista")
        
        for i, cand in enumerate(st.session_state.candidatos_lista):
            col1, col2, col3 = st.columns([3, 2, 1])
            with col1:
                st.write(f"{i+1}. {cand['nome']}")
            with col2:
                st.caption(f"Currículo: {len(cand['curriculo'])} caracteres")
            with col3:
                if st.button("Remover", key=f"remove_{i}"):
                    st.session_state.candidatos_lista.pop(i)
                    st.rerun()
        
    st.markdown("---")

    if st.button("Gerar Ranking", type="primary", use_container_width=True):
        with st.spinner(f"Analisando {len(st.session_state.candidatos_lista)} candidatos..."):
            candidatos_adaptados = []
            for cand in st.session_state.candidatos_lista:
                candidatos_adaptados.append({'nome': cand['nome'],'cv': cand['curriculo']})
            
            ranking = analista.analisar_multiplos_candidatos(candidatos_adaptados, vaga_ranking)
        
        st.success(f"Ranking gerado com {len(ranking)} candidatos!")
        
        dados_tabela = []
        for cand in ranking:
            hard_skills_limpos = [skill.replace('-', ' ').title() for skill in cand['hard_skills'][:3]]
            
            soft_skills_amigaveis = []
            if cand.get('soft_skills'):
                nomes_amigaveis = {'comunicacao': 'Comunicação','trabalho_equipe': 'Trabalho em Equipe', 'lideranca': 'Liderança','resolucao_problemas': 'Resolução de Problemas'}
                for skill in cand['soft_skills'][:2]:
                    skill_nome = skill.split(' (')[0]  
                    nome_amigavel = nomes_amigaveis.get(skill_nome, skill_nome)
                    soft_skills_amigaveis.append(nome_amigavel)
            
            dados_tabela.append({
                'Posição': cand['posicao'],
                'Candidato': cand['nome'],
                'Score': cand['score'],
                'Hard Skills': ', '.join(hard_skills_limpos),
                'Soft Skills': ', '.join(soft_skills_amigaveis) if soft_skills_amigaveis else 'Nenhuma',
                'Recomendação': cand['recomendacao']
            })
        
        df = pd.DataFrame(dados_tabela)
        st.dataframe(df, width='stretch') 
        
        st.subheader("Top 3 Candidatos")
        cols = st.columns(3)
        for i, cand in enumerate(ranking[:3]):
            with cols[i]:
                
                st.markdown(f"**{cand['nome']} - {cand['score']} pts**")
                
                hard_skills_limpos = [skill.replace('-', ' ').title() for skill in cand['hard_skills'][:3]]
                st.markdown(f"**Hard Skills:** {', '.join(hard_skills_limpos)}")
                
                soft_skills_amigaveis = []
                if cand.get('soft_skills'):
                    nomes_amigaveis = {
                        'comunicacao': 'Comunicação',
                        'trabalho_equipe': 'Trabalho em Equipe', 
                        'lideranca': 'Liderança',
                        'resolucao_problemas': 'Resolução de Problemas',
                        'proatividade': 'Proatividade',
                        'adaptabilidade': 'Adaptabilidade',
                        'criatividade': 'Criatividade',
                        'organizacao': 'Organização'
                    }
                    
                    for skill in cand['soft_skills'][:3]:  
                        skill_nome = skill.split(' (')[0]  
                        nome_amigavel = nomes_amigaveis.get(skill_nome, skill_nome.replace('_', ' ').title())
                        soft_skills_amigaveis.append(nome_amigavel)
                
                if soft_skills_amigaveis:
                     st.markdown(f"**Soft Skills:** {', '.join(soft_skills_amigaveis)}")
                
                
                st.markdown("---")
                
