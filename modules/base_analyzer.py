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
                keywords[sinonimo] = {'skill': skill, 'peso': dados['peso']}
        return keywords
    
    def analisar_candidato(self, cv_texto, vaga_descricao):
        cv_lower = cv_texto.lower()
        
        hard_skills_detectadas = self._detectar_hard_skills_automatico(cv_lower)
        score_hard = sum(hard_skills_detectadas.values())
        
        soft_skills_detectadas = self._detectar_soft_skills_automatico(cv_lower)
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
        
        for keyword, info in self.hard_skills_keywords.items():
            if self._buscar_palavra_chave(keyword, texto):
                skill = info['skill']
                if skill not in skills_detectadas:
                    skills_detectadas[skill] = info['peso']
        
        return skills_detectadas
    
    def _detectar_soft_skills_automatico(self, texto):
        soft_skills_detectadas = {}
        texto_lower = texto.lower()
        
        for skill_id, dados_skill in self.soft_skills.items():
            encontrou_keyword = any(
                self._buscar_palavra_chave(keyword, texto_lower) 
                for keyword in dados_skill['keywords']
            )
            
            if encontrou_keyword:
                nivel = "básico"
                if 'evidencias_avancado' in dados_skill and any(
                    evidencia in texto_lower for evidencia in dados_skill['evidencias_avancado']
                ):
                    nivel = "avançado"
                elif 'evidencias_intermediario' in dados_skill and any(
                    evidencia in texto_lower for evidencia in dados_skill['evidencias_intermediario']
                ):
                    nivel = "intermediário"
                
                peso_base = dados_skill.get('peso', 5)
                peso_ajustado = peso_base * (1.5 if nivel == "avançado" else 1.2 if nivel == "intermediário" else 1.0)
                
                soft_skills_detectadas[skill_id] = {
                    'peso': peso_ajustado,
                    'nivel': nivel
                }
        
        return soft_skills_detectadas
    
    def _buscar_palavra_chave(self, palavra, texto):
        texto_com_espacos = f" {texto} "
        palavra_com_espacos = f" {palavra} "
        return palavra_com_espacos in texto_com_espacos
    
    def _calcular_maximo_possivel(self, vaga_descricao):
        vaga_lower = vaga_descricao.lower()
        max_score = 0
        
        for skill, dados in self.hard_skills.items():
            for sinonimo in dados['sinonimos']:
                if self._buscar_palavra_chave(sinonimo, vaga_lower):
                    max_score += dados['peso']
                    break
        
        return max_score if max_score > 0 else 50
    
    def _sugerir_melhorias(self, hard_skills, vaga_descricao):
        sugestoes = []
        vaga_lower = vaga_descricao.lower()
        
        for skill, dados in self.hard_skills.items():
            for sinonimo in dados['sinonimos']:
                if self._buscar_palavra_chave(sinonimo, vaga_lower):
                    if skill not in hard_skills:
                        skill_nome = skill.replace('-', ' ').title()
                        sugestoes.append(f"Aprender {skill_nome}")
                    break
        
        return sugestoes[:3] if sugestoes else ["Desenvolver habilidades técnicas"]
    
    def _gerar_recomendacao(self, score):
        if score >= 80:
            return "Fortemente recomendado - alto fit técnico"
        elif score >= 60:
            return "Recomendado - bom perfil técnico" 
        elif score >= 40:
            return "Considerar - precisa desenvolvimento"
        else:
            return "Não recomendado para esta vaga"