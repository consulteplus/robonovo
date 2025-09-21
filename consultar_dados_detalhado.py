#!/usr/bin/env python3
"""
Script para consultar dados detalhados do banco PostgreSQL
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

def conectar_banco():
    """Conecta ao banco PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("Conexao estabelecida com sucesso!")
        return conn
    except Exception as e:
        print(f"Erro ao conectar: {e}")
        return None

def consultar_tabela_cliente_servico(conn):
    """Consulta detalhada da tabela cliente_servico"""
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Contar total de registros
        cursor.execute("SELECT COUNT(*) as total FROM cliente_servico;")
        total = cursor.fetchone()['total']
        print(f"\nTOTAL DE REGISTROS: {total:,}")
        
        # Consultar alguns registros de exemplo
        cursor.execute("""
            SELECT 
                id_cliente_servico,
                id_cliente,
                id_servico,
                valor,
                numero_plano,
                data_cadastro,
                data_venda,
                origem,
                tipo_cobranca,
                anotacoes
            FROM cliente_servico 
            ORDER BY data_cadastro DESC 
            LIMIT 10;
        """)
        
        registros = cursor.fetchall()
        
        print(f"\nPRIMEIROS 10 REGISTROS (mais recentes):")
        print("=" * 120)
        
        if registros:
            # Cabeçalho
            colunas = list(registros[0].keys())
            print(" | ".join(f"{col:<12}" for col in colunas))
            print("-" * 120)
            
            # Dados
            for registro in registros:
                linha = []
                for col in colunas:
                    valor = registro[col]
                    if valor is None:
                        valor = "NULL"
                    elif isinstance(valor, datetime):
                        valor = valor.strftime("%d/%m/%Y")
                    else:
                        valor = str(valor)[:12]
                    linha.append(f"{valor:<12}")
                print(" | ".join(linha))
        
        # Estatísticas por origem
        cursor.execute("""
            SELECT 
                origem,
                COUNT(*) as quantidade,
                AVG(valor) as valor_medio,
                MIN(data_cadastro) as primeiro_cadastro,
                MAX(data_cadastro) as ultimo_cadastro
            FROM cliente_servico 
            GROUP BY origem 
            ORDER BY quantidade DESC;
        """)
        
        origens = cursor.fetchall()
        print(f"\nESTATISTICAS POR ORIGEM:")
        print("=" * 80)
        print(f"{'Origem':<20} {'Qtd':<8} {'Valor Medio':<12} {'Primeiro':<12} {'Ultimo':<12}")
        print("-" * 80)
        
        for origem in origens:
            print(f"{origem['origem']:<20} {origem['quantidade']:<8} {origem['valor_medio']:<12.2f} {origem['primeiro_cadastro'].strftime('%d/%m/%Y') if origem['primeiro_cadastro'] else 'NULL':<12} {origem['ultimo_cadastro'].strftime('%d/%m/%Y') if origem['ultimo_cadastro'] else 'NULL':<12}")
        
        # Estatísticas por tipo de cobrança
        cursor.execute("""
            SELECT 
                tipo_cobranca,
                COUNT(*) as quantidade,
                AVG(valor) as valor_medio
            FROM cliente_servico 
            GROUP BY tipo_cobranca 
            ORDER BY quantidade DESC;
        """)
        
        cobrancas = cursor.fetchall()
        print(f"\nESTATISTICAS POR TIPO DE COBRANCA:")
        print("=" * 60)
        print(f"{'Tipo Cobranca':<20} {'Qtd':<8} {'Valor Medio':<12}")
        print("-" * 60)
        
        for cobranca in cobrancas:
            print(f"{cobranca['tipo_cobranca']:<20} {cobranca['quantidade']:<8} {cobranca['valor_medio']:<12.2f}")
        
        cursor.close()
        
    except Exception as e:
        print(f"Erro ao consultar cliente_servico: {e}")

def consultar_tabela_new_servicos(conn):
    """Consulta detalhada da tabela new_servicos"""
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Contar total de registros
        cursor.execute("SELECT COUNT(*) as total FROM new_servicos;")
        total = cursor.fetchone()['total']
        print(f"\nTOTAL DE REGISTROS: {total:,}")
        
        # Consultar alguns registros de exemplo
        cursor.execute("SELECT * FROM new_servicos LIMIT 10;")
        registros = cursor.fetchall()
        
        print(f"\nPRIMEIROS 10 REGISTROS:")
        print("=" * 100)
        
        if registros:
            # Cabeçalho
            colunas = list(registros[0].keys())
            print(" | ".join(f"{col:<15}" for col in colunas))
            print("-" * 100)
            
            # Dados
            for registro in registros:
                linha = []
                for col in colunas:
                    valor = registro[col]
                    if valor is None:
                        valor = "NULL"
                    elif isinstance(valor, datetime):
                        valor = valor.strftime("%d/%m/%Y")
                    else:
                        valor = str(valor)[:15]
                    linha.append(f"{valor:<15}")
                print(" | ".join(linha))
        
        cursor.close()
        
    except Exception as e:
        print(f"Erro ao consultar new_servicos: {e}")

def main():
    """Função principal"""
    print("CONSULTA DETALHADA - BANCO WEB_DRIVER")
    print("=" * 60)
    
    # Conectar ao banco
    conn = conectar_banco()
    if not conn:
        return
    
    try:
        # Consultar tabela cliente_servico
        print("\n" + "="*60)
        print("TABELA: CLIENTE_SERVICO")
        print("="*60)
        consultar_tabela_cliente_servico(conn)
        
        # Consultar tabela new_servicos
        print("\n" + "="*60)
        print("TABELA: NEW_SERVICOS")
        print("="*60)
        consultar_tabela_new_servicos(conn)
        
        print(f"\n{'='*60}")
        print("CONSULTA CONCLUIDA!")
        
    except Exception as e:
        print(f"Erro durante a consulta: {e}")
    
    finally:
        conn.close()
        print("Conexao fechada")

if __name__ == "__main__":
    main()



