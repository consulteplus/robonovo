import requests
import json

try:
    response = requests.get('http://localhost:8000/api/etapas-kanban/')
    data = response.json()
    
    print('=== TESTE DA API ===')
    print(f'Status Code: {response.status_code}')
    print(f'Success: {data.get("success")}')
    
    etapas = data.get('etapas', [])
    print(f'Total etapas retornadas: {len(etapas)}')
    
    print('\n=== TODAS AS ETAPAS (DA API) ===')
    for etapa in etapas:
        print(f'- {etapa["nome"]} ({etapa["codigo"]}): Ativo = {etapa["ativo"]}')
    
    print('\n=== ETAPAS ATIVAS (FILTRADAS) ===')
    etapas_ativas = [e for e in etapas if e['ativo'] == True]
    for etapa in etapas_ativas:
        print(f'- {etapa["nome"]} ({etapa["codigo"]})')
    
    print(f'\nResultado: {len(etapas_ativas)} etapas ativas de {len(etapas)} total')
    
except Exception as e:
    print(f'Erro: {e}')
