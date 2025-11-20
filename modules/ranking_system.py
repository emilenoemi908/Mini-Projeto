class SistemaRanking:
    def __init__(self, analisador):
        self.analisador = analisador
    
    def gerar_ranking(self, candidatos, vaga_descricao):
        resultados = []
        
        for i, candidato in enumerate(candidatos):
            analise = self.analisador.analisar_candidato(
                candidato['cv'], 
                vaga_descricao
            )
            
            resultados.append({
                'id': candidato.get('id', i+1),
                'nome': candidato.get('nome', f'Candidato {i+1}'),
                'score': analise['score'],
                'hard_skills': list(analise['hard_skills_detectadas'].keys()),
                'soft_skills': list(analise['soft_skills_detectadas'].keys()),
                'recomendacao': analise['recomendacao']
            })
        
        resultados.sort(key=lambda x: x['score'], reverse=True)
        
        for i, resultado in enumerate(resultados):
            resultado['posicao'] = i + 1
        
        return resultados
