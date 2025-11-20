from modules.base_analyzer import AnalisadorBaseLocal
from modules.ranking_system import SistemaRanking
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json

load_dotenv()

class AnalistaRHCompleto:
    def __init__(self):
        self.analisador_local = AnalisadorBaseLocal()
        self.ranking_system = SistemaRanking(self.analisador_local)
        
        try:
            genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
            self.modelo_gemini = genai.GenerativeModel('gemini-1.5-flash')
            self.gemini_disponivel = True
        except:
            self.gemini_disponivel = False
    
    def analisar_candidato(self, cv_texto, vaga_descricao):
        analise_base = self.analisador_local.analisar_candidato(cv_texto, vaga_descricao)
        
        if self.gemini_disponivel:
            try:
                contexto_gemini = self._obter_contexto_gemini(cv_texto, vaga_descricao)
                analise_base['contexto_gemini'] = contexto_gemini
            except:
                pass
        
        return analise_base
    
    def analisar_multiplos_candidatos(self, candidatos, vaga_descricao):
        return self.ranking_system.gerar_ranking(candidatos, vaga_descricao)
    
    def _obter_contexto_gemini(self, cv_texto, vaga_descricao):
        prompt = f"""
        Baseado nesta análise técnica, adicione insights contextuais:

        VAGA: {vaga_descricao}
        CV: {cv_texto}

        Forneça insights sobre fit cultural e potencial.
        """
        
        resposta = self.modelo_gemini.generate_content(prompt)
        return resposta.text
