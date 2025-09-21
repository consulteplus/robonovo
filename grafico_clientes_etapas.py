#!/usr/bin/env python3
"""
Script para gerar gráfico de clientes por etapa baseado na data de venda
Etapa 1 = clientes até o 14º dia
Etapa 2 = Clientes entre o 15º dia e o 29 dia
Etapa 3 = Clientes entre o dia 30 e 44
Etapa 4 = Clientes entre 45 e 60 dias
"""

import psycopg2
import psycopg2.extras
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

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
        print("Conexão estabelecida com sucesso!")
        return conn
    except Exception as e:
        print(f"Erro ao conectar: {e}")
        return None

def classificar_etapa(dias_venda):
    """Classifica o cliente em uma etapa baseado nos dias desde a venda"""
    if dias_venda <= 14:
        return 1
    elif dias_venda <= 29:
        return 2
    elif dias_venda <= 44:
        return 3
    elif dias_venda <= 60:
        return 4
    else:
        return 5  # Mais de 60 dias

def obter_dados_vendas(conn):
    """Obtém dados de vendas do banco"""
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Query para buscar dados de vendas
        # Assumindo que existe uma tabela com dados de vendas e data
        # Vou tentar algumas possibilidades comuns de nomes de tabelas e campos
        
        queries_possiveis = [
            # Tentativa 1: tabela cliente_servico com campo data_venda
            """
            SELECT data_venda, COUNT(*) as quantidade
            FROM cliente_servico 
            WHERE data_venda IS NOT NULL
            GROUP BY data_venda
            ORDER BY data_venda
            """,
            # Tentativa 2: tabela cliente_servico com campo data_cadastro
            """
            SELECT data_cadastro as data_venda, COUNT(*) as quantidade
            FROM cliente_servico 
            WHERE data_cadastro IS NOT NULL
            GROUP BY data_cadastro
            ORDER BY data_cadastro
            """,
            # Tentativa 3: tabela cliente_servico com campo data_habilitacao
            """
            SELECT data_habilitacao as data_venda, COUNT(*) as quantidade
            FROM cliente_servico 
            WHERE data_habilitacao IS NOT NULL
            GROUP BY data_habilitacao
            ORDER BY data_habilitacao
            """
        ]
        
        dados = None
        for i, query in enumerate(queries_possiveis):
            try:
                print(f"Tentativa {i+1}: Executando query...")
                cursor.execute(query)
                dados = cursor.fetchall()
                if dados:
                    print(f"✓ Dados encontrados com a query {i+1}")
                    break
            except Exception as e:
                print(f"✗ Query {i+1} falhou: {e}")
                continue
        
        cursor.close()
        return dados
        
    except Exception as e:
        print(f"Erro ao obter dados de vendas: {e}")
        return None

def processar_dados_etapas(dados_vendas):
    """Processa os dados e classifica por etapas"""
    if not dados_vendas:
        return None
    
    hoje = datetime.now().date()
    etapas = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}  # 5 = mais de 60 dias
    
    for registro in dados_vendas:
        data_venda = registro['data_venda']
        quantidade = registro['quantidade']
        
        # Converter para date se necessário
        if isinstance(data_venda, str):
            try:
                data_venda = datetime.strptime(data_venda, '%Y-%m-%d').date()
            except:
                try:
                    data_venda = datetime.strptime(data_venda, '%d/%m/%Y').date()
                except:
                    continue
        elif isinstance(data_venda, datetime):
            data_venda = data_venda.date()
        elif not isinstance(data_venda, type(hoje)):
            continue
        
        # Calcular dias desde a venda
        dias_venda = (hoje - data_venda).days
        
        # Classificar em etapa
        etapa = classificar_etapa(dias_venda)
        etapas[etapa] += quantidade
    
    return etapas

def gerar_grafico_etapas(etapas):
    """Gera o gráfico de clientes por etapa"""
    if not etapas:
        print("Nenhum dado para gerar o gráfico")
        return
    
    # Preparar dados para o gráfico
    labels = [
        'Etapa 1\n(1-14 dias)',
        'Etapa 2\n(15-29 dias)', 
        'Etapa 3\n(30-44 dias)',
        'Etapa 4\n(45-60 dias)',
        'Mais de 60 dias'
    ]
    
    valores = [etapas[1], etapas[2], etapas[3], etapas[4], etapas[5]]
    cores = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    
    # Criar figura e eixos
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Gráfico de barras
    bars = ax1.bar(labels, valores, color=cores, alpha=0.8, edgecolor='black', linewidth=1)
    ax1.set_title('Clientes por Etapa (Baseado na Data de Venda)', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Quantidade de Clientes', fontsize=12)
    ax1.grid(True, alpha=0.3)
    
    # Adicionar valores nas barras
    for bar, valor in zip(bars, valores):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + max(valores)*0.01,
                f'{valor:,}', ha='center', va='bottom', fontweight='bold')
    
    # Gráfico de pizza
    # Filtrar apenas etapas com valores > 0
    valores_nao_zero = [(label, valor) for label, valor in zip(labels, valores) if valor > 0]
    if valores_nao_zero:
        labels_pizza, valores_pizza = zip(*valores_nao_zero)
        cores_pizza = cores[:len(valores_pizza)]
        
        wedges, texts, autotexts = ax2.pie(valores_pizza, labels=labels_pizza, colors=cores_pizza, 
                                          autopct='%1.1f%%', startangle=90)
        ax2.set_title('Distribuição Percentual por Etapa', fontsize=14, fontweight='bold')
        
        # Melhorar a aparência dos textos
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
    
    # Ajustar layout
    plt.tight_layout()
    
    # Salvar gráfico
    plt.savefig('clientes_por_etapa.png', dpi=300, bbox_inches='tight')
    print("Gráfico salvo como 'clientes_por_etapa.png'")
    
    # Mostrar gráfico
    plt.show()

def gerar_relatorio_detalhado(etapas):
    """Gera um relatório detalhado das etapas"""
    print("\n" + "="*60)
    print("RELATÓRIO DETALHADO - CLIENTES POR ETAPA")
    print("="*60)
    
    total_clientes = sum(etapas.values())
    
    print(f"Data do relatório: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"Total de clientes: {total_clientes:,}")
    print("-"*60)
    
    etapas_info = [
        (1, "1-14 dias", etapas[1]),
        (2, "15-29 dias", etapas[2]),
        (3, "30-44 dias", etapas[3]),
        (4, "45-60 dias", etapas[4]),
        (5, "Mais de 60 dias", etapas[5])
    ]
    
    for etapa, periodo, quantidade in etapas_info:
        percentual = (quantidade / total_clientes * 100) if total_clientes > 0 else 0
        print(f"Etapa {etapa} ({periodo:>12}): {quantidade:>6,} clientes ({percentual:>5.1f}%)")
    
    print("-"*60)
    
    # Análise adicional
    clientes_ativos = etapas[1] + etapas[2]  # Etapas 1 e 2
    clientes_em_risco = etapas[3] + etapas[4]  # Etapas 3 e 4
    clientes_inativos = etapas[5]  # Mais de 60 dias
    
    print("ANÁLISE POR CATEGORIA:")
    print(f"Clientes Ativos (1-29 dias):     {clientes_ativos:>6,} ({(clientes_ativos/total_clientes*100):>5.1f}%)")
    print(f"Clientes em Risco (30-60 dias):  {clientes_em_risco:>6,} ({(clientes_em_risco/total_clientes*100):>5.1f}%)")
    print(f"Clientes Inativos (+60 dias):    {clientes_inativos:>6,} ({(clientes_inativos/total_clientes*100):>5.1f}%)")

def main():
    """Função principal"""
    print("Gráfico de Clientes por Etapa - Baseado na Data de Venda")
    print("="*60)
    
    # Conectar ao banco
    conn = conectar_banco()
    if not conn:
        return
    
    try:
        # Obter dados de vendas
        print("Obtendo dados de vendas...")
        dados_vendas = obter_dados_vendas(conn)
        
        if not dados_vendas:
            print("Nenhum dado de venda encontrado. Verifique as tabelas disponíveis.")
            return
        
        print(f"Encontrados {len(dados_vendas)} registros de vendas")
        
        # Processar dados por etapas
        print("Processando dados por etapas...")
        etapas = processar_dados_etapas(dados_vendas)
        
        if not etapas:
            print("Erro ao processar dados")
            return
        
        # Gerar relatório
        gerar_relatorio_detalhado(etapas)
        
        # Gerar gráfico
        print("\nGerando gráfico...")
        gerar_grafico_etapas(etapas)
        
        print("\nProcesso concluído com sucesso!")
        
    except Exception as e:
        print(f"Erro durante o processamento: {e}")
    
    finally:
        conn.close()
        print("Conexão fechada")

if __name__ == "__main__":
    main()
