#!/usr/bin/env python3
"""
Resumo completo dos dados do banco web_driver
"""

import psycopg2
import psycopg2.extras
from datetime import datetime

# Configurações do banco
DB_CONFIG = {
    'dbname': 'web_driver',
    'user': 'admin',
    'password': 'qualidade@trunks.57',
    'host': '187.62.153.52',
    'port': '5432'
}

def main():
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    print("=" * 80)
    print("RESUMO DO BANCO WEB_DRIVER")
    print("=" * 80)
    
    # 1. Informações gerais
    cursor.execute("SELECT version();")
    version = cursor.fetchone()['version']
    print(f"PostgreSQL Version: {version}")
    
    # 2. Tabelas
    cursor.execute("""
        SELECT table_name, 
               (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as colunas
        FROM information_schema.tables t
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)
    
    tabelas = cursor.fetchall()
    print(f"\nTABELAS ENCONTRADAS ({len(tabelas)}):")
    print("-" * 50)
    for tabela in tabelas:
        print(f"- {tabela['table_name']} ({tabela['colunas']} colunas)")
    
    # 3. Dados da tabela cliente_servico
    print(f"\n" + "="*50)
    print("TABELA: CLIENTE_SERVICO")
    print("="*50)
    
    # Total de registros
    cursor.execute("SELECT COUNT(*) as total FROM cliente_servico;")
    total = cursor.fetchone()['total']
    print(f"Total de registros: {total:,}")
    
    # Período dos dados
    cursor.execute("""
        SELECT 
            MIN(data_cadastro) as primeiro,
            MAX(data_cadastro) as ultimo
        FROM cliente_servico;
    """)
    periodo = cursor.fetchone()
    print(f"Periodo: {periodo['primeiro'].strftime('%d/%m/%Y')} a {periodo['ultimo'].strftime('%d/%m/%Y')}")
    
    # Valores
    cursor.execute("""
        SELECT 
            MIN(valor) as menor_valor,
            MAX(valor) as maior_valor,
            AVG(valor) as valor_medio,
            SUM(valor) as valor_total
        FROM cliente_servico;
    """)
    valores = cursor.fetchone()
    print(f"Valores: R$ {valores['menor_valor']:.2f} - R$ {valores['maior_valor']:.2f}")
    print(f"Valor medio: R$ {valores['valor_medio']:.2f}")
    print(f"Valor total: R$ {valores['valor_total']:,.2f}")
    
    # Origens
    cursor.execute("""
        SELECT origem, COUNT(*) as qtd, AVG(valor) as valor_medio
        FROM cliente_servico 
        GROUP BY origem 
        ORDER BY qtd DESC;
    """)
    origens = cursor.fetchall()
    print(f"\nOrigens dos clientes:")
    for origem in origens:
        print(f"  - {origem['origem']}: {origem['qtd']:,} clientes (R$ {origem['valor_medio']:.2f} medio)")
    
    # Tipos de cobrança
    cursor.execute("""
        SELECT tipo_cobranca, COUNT(*) as qtd
        FROM cliente_servico 
        GROUP BY tipo_cobranca 
        ORDER BY qtd DESC;
    """)
    cobrancas = cursor.fetchall()
    print(f"\nTipos de cobrança:")
    for cobranca in cobrancas:
        print(f"  - {cobranca['tipo_cobranca']}: {cobranca['qtd']:,} clientes")
    
    # Últimos registros
    cursor.execute("""
        SELECT 
            id_cliente_servico,
            id_cliente,
            valor,
            data_cadastro,
            origem
        FROM cliente_servico 
        ORDER BY data_cadastro DESC 
        LIMIT 5;
    """)
    ultimos = cursor.fetchall()
    print(f"\nUltimos 5 registros:")
    for reg in ultimos:
        print(f"  ID: {reg['id_cliente_servico']}, Cliente: {reg['id_cliente']}, Valor: R$ {reg['valor']:.2f}, Data: {reg['data_cadastro'].strftime('%d/%m/%Y')}, Origem: {reg['origem']}")
    
    # 4. Tabela new_servicos
    print(f"\n" + "="*50)
    print("TABELA: NEW_SERVICOS")
    print("="*50)
    
    cursor.execute("SELECT COUNT(*) as total FROM new_servicos;")
    total_new = cursor.fetchone()['total']
    print(f"Total de registros: {total_new}")
    
    if total_new == 0:
        print("Tabela vazia")
    else:
        cursor.execute("SELECT * FROM new_servicos LIMIT 3;")
        registros = cursor.fetchall()
        print("Primeiros registros:")
        for reg in registros:
            print(f"  {dict(reg)}")
    
    cursor.close()
    conn.close()
    
    print(f"\n" + "="*80)
    print("CONSULTA CONCLUIDA")
    print("="*80)

if __name__ == "__main__":
    main()



