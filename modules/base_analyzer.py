import json
import re

class AnalisadorBaseLocal:
    def __init__(self):
        self.hard_skills = self._carregar_json('data/hard_skills.json')
        self.soft_skills = self._carregar_json('data/soft_skills.json')
        self.hard_skills_keywords = self._criar_keywords_hard_skills()
    
    def _carregar_json(self, arquivo):
        try:
            with open(arquivo, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Erro ao carregar {arquivo}: {e}")
            return {}
    
    def _criar_keywords_hard_skills(self):
        keywords = {}
        for skill, dados in self.hard_skills.items():
            for sinonimo in dados['sinonimos']:
                keywords[sinonimo.lower()] = {'skill': skill, 'peso': dados['peso']}
        return keywords
    
    def analisar_candidato(self, cv_texto, vaga_descricao):
        cv_lower = cv_texto.lower()
        
        hard_skills_detectadas = self._detectar_hard_skills_automatico(cv_texto)
        score_hard = sum(hard_skills_detectadas.values())
        
        soft_skills_detectadas = self._detectar_soft_skills_automatico(cv_texto)
        score_soft = sum([dados['peso'] for dados in soft_skills_detectadas.values()])

        max_score_hard = self._calcular_maximo_possivel(vaga_descricao)
        score_hard_normalizado = min((score_hard / max_score_hard) * 100, 100) if max_score_hard > 0 else 0
        
        score_final = (score_hard_normalizado * 0.7) + (score_soft * 0.3)
        
     
        return {
            "score": int(score_final),
            "pontos_fortes": list(hard_skills_detectadas.keys())[:3],
            "pontos_fracos": self._sugerir_melhorias(hard_skills_detectadas, vaga_descricao),
            "compatibilidade": f"{int(score_final)}% de compatibilidade técnica",
            "recomendacao": self._gerar_recomendacao(score_final),
            "hard_skills_detectadas": hard_skills_detectadas,
            "soft_skills_detectadas": soft_skills_detectadas,
            "score_soft_skills": int(score_soft),
            "debug": {
                "score_hard_bruto": score_hard,
                "score_hard_normalizado": int(score_hard_normalizado),
                "max_score_possivel": max_score_hard,
                "score_soft_bruto": score_soft
            }
        }
    
    def _detectar_hard_skills_automatico(self, texto):
        skills_detectadas = {}
        texto_lower = texto.lower()
        
        secao_habilidades = self._extrair_secao(texto, 'HABILIDADES TÉCNICAS:')
        texto_busca = secao_habilidades if secao_habilidades else texto_lower
        
        
        for keyword, info in self.hard_skills_keywords.items():
            if self._buscar_palavra_chave(keyword, texto_busca):
                skill = info['skill']
                if skill not in skills_detectadas:
                    skills_detectadas[skill] = info['peso']
        
        return skills_detectadas
    
    def _detectar_soft_skills_automatico(self, texto):
        soft_skills_detectadas = {}
        texto_lower = texto.lower()
        
        secao_competencias = self._extrair_secao(texto, 'COMPETÊNCIAS COMPORTAMENTAIS:')
        texto_busca = secao_competencias if secao_competencias else texto_lower
        
        
        for skill_id, dados_skill in self.soft_skills.items():
            try:
                if 'keywords' not in dados_skill:
                    continue
                    
                encontrou_keyword = any(
                    self._buscar_palavra_chave(keyword, texto_busca) or 
                    self._buscar_palavra_chave(keyword, texto_lower)
                    for keyword in dados_skill['keywords']
                )
                
                if encontrou_keyword:
                    nivel = "básico"
                    evidencia_encontrada = None
                    
                    if 'evidencias_avancado' in dados_skill:
                        for evidencia in dados_skill['evidencias_avancado']:
                            if self._buscar_palavra_chave(evidencia, texto_lower):
                                nivel = "avançado"
                                evidencia_encontrada = evidencia
                                break
                    
                    if nivel == "básico" and 'evidencias_intermediario' in dados_skill:
                        for evidencia in dados_skill['evidencias_intermediario']:
                            if self._buscar_palavra_chave(evidencia, texto_lower):
                                nivel = "intermediário"
                                evidencia_encontrada = evidencia
                                break
                    
                    peso_base = dados_skill.get('peso', 5)
                    peso_ajustado = peso_base * (1.5 if nivel == "avançado" else 1.2 if nivel == "intermediário" else 1.0)
                    
                    soft_skills_detectadas[skill_id] = {
                        'peso': peso_ajustado,
                        'nivel': nivel
                    }
                    
                    
            except Exception as e:
                print(f"Erro em {skill_id}: {e}")
                continue
        
        return soft_skills_detectadas
    
    def _extrair_secao(self, texto, marcador):
        if marcador in texto:
            inicio = texto.find(marcador) + len(marcador)
            proximos_marcadores = ['\n\n', 'EXPERIÊNCIA PROFISSIONAL:', 'FORMAÇÃO ACADÊMICA:', 'REALIZAÇÕES:']
            fim = len(texto)
            
            for marcador_proximo in proximos_marcadores:
                pos = texto.find(marcador_proximo, inicio)
                if pos != -1 and pos < fim:
                    fim = pos
            
            secao = texto[inicio:fim].strip()
            return secao.lower() if secao else None
        return None
    
    def _buscar_palavra_chave(self, palavra, texto):
        texto_limpo = re.sub(r'[^\w\s]', ' ', texto)
        texto_limpo = re.sub(r'\s+', ' ', texto_limpo).strip()
        
        pattern = r'\b' + re.escape(palavra.lower()) + r'\b'
        return bool(re.search(pattern, f" {texto_limpo} "))
    
    def _calcular_maximo_possivel(self, vaga_descricao):
        vaga_lower = vaga_descricao.lower()
        max_score = 0
        skills_detectadas = []
        
        if 'REQUISITOS OBRIGATÓRIOS:' in vaga_descricao:
            secao_obrigatorios = self._extrair_secao_vaga(vaga_descricao, 'REQUISITOS OBRIGATÓRIOS:')
            vaga_busca = secao_obrigatorios if secao_obrigatorios else vaga_lower
        else:
            vaga_busca = vaga_lower
        
       
        for skill, dados in self.hard_skills.items():
            for sinonimo in dados['sinonimos']:
                if self._buscar_palavra_chave(sinonimo, vaga_busca):
                    max_score += dados['peso']
                    skills_detectadas.append(skill)
                    break
        
        return max(max_score, 50)
    
    def _extrair_secao_vaga(self, texto, marcador):
        if marcador in texto:
            inicio = texto.find(marcador) + len(marcador)
            fim = texto.find('\n\n', inicio)
            if fim == -1:
                fim = len(texto)
            
            secao = texto[inicio:fim].strip()
            return secao.lower() if secao else None
        return None
    
    def _sugerir_melhorias(self, hard_skills, vaga_descricao):
        sugestoes = []
        vaga_lower = vaga_descricao.lower()
        skills_vaga = set()
        
        for skill, dados in self.hard_skills.items():
            for sinonimo in dados['sinonimos']:
                if self._buscar_palavra_chave(sinonimo, vaga_lower):
                    skills_vaga.add(skill)
                    break
        
        skills_faltantes = []
        for skill in skills_vaga:
            if skill not in hard_skills:
                skill_nome = skill.replace('-', ' ').title()
                peso = self.hard_skills[skill]['peso']
                skills_faltantes.append((peso, f"Aprender {skill_nome}"))
        
        skills_faltantes.sort(reverse=True, key=lambda x: x[0])
        
        total_skills_vaga = len(skills_vaga)
        skills_possuidas = len([s for s in skills_vaga if s in hard_skills])
        
        if skills_faltantes:
            if skills_possuidas >= total_skills_vaga * 0.7: 
                sugestoes_criticas = [sug[1] for sug in skills_faltantes if sug[0] >= 7]
                if sugestoes_criticas:
                    return sugestoes_criticas[:2]
                else:
                    return ["Aprimorar conhecimentos técnicos"]
            
            elif skills_possuidas >= total_skills_vaga * 0.5:  # Tem 50-69% das skills
                sugestoes_importantes = [sug[1] for sug in skills_faltantes if sug[0] >= 6]
                return sugestoes_importantes[:3] if sugestoes_importantes else ["Desenvolver habilidades técnicas"]
            
            else:
                return [sug[1] for sug in skills_faltantes[:3]] if skills_faltantes else ["Desenvolver habilidades técnicas"]
        
        else:
           return ["Aprimorar conhecimentos avançados"]
        
    def _gerar_recomendacao(self, score):
        if score >= 80:
            return "Fortemente recomendado - alto fit técnico"
        elif score >= 60:
            return "Recomendado - bom perfil técnico" 
        elif score >= 50:
            return "Considerar - precisa desenvolvimento"
        else:
            return "Não recomendado para esta vaga"
