#!/usr/bin/env python3
"""
Script para consultar dados do banco PostgreSQL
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
        print("✅ Conexão estabelecida com sucesso!")
        return conn
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
        return None

def listar_tabelas(conn):
    """Lista todas as tabelas do banco"""
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT table_name, table_type 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        
        tabelas = cursor.fetchall()
        print(f"\n📋 Tabelas encontradas ({len(tabelas)}):")
        print("-" * 50)
        
        for tabela, tipo in tabelas:
            print(f"• {tabela} ({tipo})")
        
        cursor.close()
        return [tabela[0] for tabela in tabelas]
        
    except Exception as e:
        print(f"❌ Erro ao listar tabelas: {e}")
        return []

def consultar_estrutura_tabela(conn, nome_tabela):
    """Consulta a estrutura de uma tabela"""
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default,
                character_maximum_length
            FROM information_schema.columns 
            WHERE table_name = %s 
            ORDER BY ordinal_position;
        """, (nome_tabela,))
        
        colunas = cursor.fetchall()
        print(f"\n🔍 Estrutura da tabela '{nome_tabela}':")
        print("-" * 80)
        print(f"{'Campo':<25} {'Tipo':<20} {'Nulo':<8} {'Padrão':<15} {'Tamanho'}")
        print("-" * 80)
        
        for coluna in colunas:
            nome, tipo, nulo, padrao, tamanho = coluna
            tamanho_str = f"({tamanho})" if tamanho else ""
            padrao_str = str(padrao)[:14] if padrao else ""
            print(f"{nome:<25} {tipo:<20} {nulo:<8} {padrao_str:<15} {tamanho_str}")
        
        cursor.close()
        return colunas
        
    except Exception as e:
        print(f"❌ Erro ao consultar estrutura: {e}")
        return []

def contar_registros(conn, nome_tabela):
    """Conta registros de uma tabela"""
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {nome_tabela};")
        count = cursor.fetchone()[0]
        print(f"📊 Total de registros: {count:,}")
        cursor.close()
        return count
    except Exception as e:
        print(f"❌ Erro ao contar registros: {e}")
        return 0

def consultar_amostra_dados(conn, nome_tabela, limite=5):
    """Consulta uma amostra dos dados de uma tabela"""
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(f"SELECT * FROM {nome_tabela} LIMIT %s;", (limite,))
        
        registros = cursor.fetchall()
        if registros:
            print(f"\n📄 Amostra dos dados (primeiros {len(registros)} registros):")
            print("-" * 100)
            
            # Mostrar cabeçalhos
            colunas = list(registros[0].keys())
            print(" | ".join(f"{col:<15}" for col in colunas))
            print("-" * 100)
            
            # Mostrar dados
            for registro in registros:
                linha = []
                for col in colunas:
                    valor = registro[col]
                    if valor is None:
                        valor = "NULL"
                    elif isinstance(valor, datetime):
                        valor = valor.strftime("%d/%m/%Y %H:%M")
                    else:
                        valor = str(valor)[:15]
                    linha.append(f"{valor:<15}")
                print(" | ".join(linha))
        else:
            print("📭 Tabela vazia")
        
        cursor.close()
        return registros
        
    except Exception as e:
        print(f"❌ Erro ao consultar dados: {e}")
        return []

def consultar_tabelas_relacionadas(conn):
    """Consulta informações sobre relacionamentos entre tabelas"""
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                tc.table_name,
                kcu.column_name,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.table_schema = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
            ORDER BY tc.table_name, kcu.column_name;
        """)
        
        relacionamentos = cursor.fetchall()
        if relacionamentos:
            print(f"\n🔗 Relacionamentos encontrados ({len(relacionamentos)}):")
            print("-" * 80)
            for rel in relacionamentos:
                tabela, coluna, tabela_ref, coluna_ref = rel
                print(f"• {tabela}.{coluna} → {tabela_ref}.{coluna_ref}")
        else:
            print("\n🔗 Nenhum relacionamento encontrado")
        
        cursor.close()
        return relacionamentos
        
    except Exception as e:
        print(f"❌ Erro ao consultar relacionamentos: {e}")
        return []

def main():
    """Função principal"""
    print("🔍 Consulta ao Banco PostgreSQL - web_driver")
    print("=" * 60)
    
    # Conectar ao banco
    conn = conectar_banco()
    if not conn:
        return
    
    try:
        # Listar tabelas
        tabelas = listar_tabelas(conn)
        
        if not tabelas:
            print("❌ Nenhuma tabela encontrada")
            return
        
        # Consultar relacionamentos
        consultar_tabelas_relacionadas(conn)
        
        # Para cada tabela, mostrar estrutura e dados
        for tabela in tabelas:
            print(f"\n{'='*60}")
            print(f"📋 TABELA: {tabela.upper()}")
            print(f"{'='*60}")
            
            # Estrutura
            consultar_estrutura_tabela(conn, tabela)
            
            # Contagem
            count = contar_registros(conn, tabela)
            
            # Amostra de dados (apenas se tiver registros)
            if count > 0:
                consultar_amostra_dados(conn, tabela)
            else:
                print("📭 Tabela vazia")
        
        print(f"\n{'='*60}")
        print("✅ Consulta concluída!")
        
    except Exception as e:
        print(f"❌ Erro durante a consulta: {e}")
    
    finally:
        conn.close()
        print("🔌 Conexão fechada")

if __name__ == "__main__":
    main()



