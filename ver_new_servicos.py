#!/usr/bin/env python3
"""
Script para ver dados da tabela new_servicos
"""

import psycopg2
import psycopg2.extras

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
    
    # Contar registros
    cursor.execute("SELECT COUNT(*) as total FROM new_servicos;")
    total = cursor.fetchone()['total']
    print(f"Total de registros em new_servicos: {total}")
    
    # Ver estrutura
    cursor.execute("""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns 
        WHERE table_name = 'new_servicos'
        ORDER BY ordinal_position;
    """)
    
    colunas = cursor.fetchall()
    print(f"\nEstrutura da tabela new_servicos:")
    for col in colunas:
        print(f"- {col['column_name']}: {col['data_type']} ({'NULL' if col['is_nullable'] == 'YES' else 'NOT NULL'})")
    
    # Ver alguns dados
    cursor.execute("SELECT * FROM new_servicos LIMIT 5;")
    registros = cursor.fetchall()
    
    print(f"\nPrimeiros 5 registros:")
    for i, reg in enumerate(registros, 1):
        print(f"\nRegistro {i}:")
        for key, value in reg.items():
            print(f"  {key}: {value}")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()



