#!/usr/bin/env python3
"""
Script para gerar relatório de clientes por etapa baseado na data de venda
Versão simplificada sem gráficos - apenas relatório em texto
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
        
        # Query para buscar dados de vendas da tabela cliente_servico
        query = """
            SELECT data_venda, COUNT(*) as quantidade
            FROM cliente_servico 
            WHERE data_venda IS NOT NULL
            GROUP BY data_venda
            ORDER BY data_venda
        """
        
        cursor.execute(query)
        dados = cursor.fetchall()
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

def gerar_relatorio_detalhado(etapas):
    """Gera um relatório detalhado das etapas"""
    print("\n" + "="*80)
    print("RELATÓRIO DETALHADO - CLIENTES POR ETAPA")
    print("="*80)
    
    total_clientes = sum(etapas.values())
    
    print(f"Data do relatório: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"Total de clientes: {total_clientes:,}")
    print("-"*80)
    
    etapas_info = [
        (1, "1-14 dias", etapas[1]),
        (2, "15-29 dias", etapas[2]),
        (3, "30-44 dias", etapas[3]),
        (4, "45-60 dias", etapas[4]),
        (5, "Mais de 60 dias", etapas[5])
    ]
    
    print(f"{'Etapa':<8} {'Período':<15} {'Quantidade':<12} {'Percentual':<12}")
    print("-"*80)
    
    for etapa, periodo, quantidade in etapas_info:
        percentual = (quantidade / total_clientes * 100) if total_clientes > 0 else 0
        print(f"Etapa {etapa:<3} {periodo:<15} {quantidade:>8,}     {percentual:>8.1f}%")
    
    print("-"*80)
    
    # Análise adicional
    clientes_ativos = etapas[1] + etapas[2]  # Etapas 1 e 2
    clientes_em_risco = etapas[3] + etapas[4]  # Etapas 3 e 4
    clientes_inativos = etapas[5]  # Mais de 60 dias
    
    print("\nANÁLISE POR CATEGORIA:")
    print("-"*50)
    print(f"Clientes Ativos (1-29 dias):     {clientes_ativos:>6,} ({(clientes_ativos/total_clientes*100):>5.1f}%)")
    print(f"Clientes em Risco (30-60 dias):  {clientes_em_risco:>6,} ({(clientes_em_risco/total_clientes*100):>5.1f}%)")
    print(f"Clientes Inativos (+60 dias):    {clientes_inativos:>6,} ({(clientes_inativos/total_clientes*100):>5.1f}%)")
    
    # Recomendações
    print("\nRECOMENDAÇÕES:")
    print("-"*50)
    if clientes_inativos > total_clientes * 0.4:
        print("⚠️  ALERTA: Mais de 40% dos clientes estão inativos (+60 dias)")
        print("   Recomendação: Implementar campanhas de reativação")
    
    if clientes_em_risco > total_clientes * 0.25:
        print("⚠️  ATENÇÃO: Mais de 25% dos clientes estão em risco (30-60 dias)")
        print("   Recomendação: Ações preventivas de retenção")
    
    if clientes_ativos < total_clientes * 0.3:
        print("⚠️  CUIDADO: Menos de 30% dos clientes estão ativos (1-29 dias)")
        print("   Recomendação: Revisar estratégias de engajamento")
    
    print("\n" + "="*80)

def salvar_relatorio_arquivo(etapas):
    """Salva o relatório em um arquivo de texto"""
    total_clientes = sum(etapas.values())
    
    with open('relatorio_clientes_etapas.txt', 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("RELATÓRIO DETALHADO - CLIENTES POR ETAPA\n")
        f.write("="*80 + "\n")
        f.write(f"Data do relatório: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        f.write(f"Total de clientes: {total_clientes:,}\n")
        f.write("-"*80 + "\n")
        
        etapas_info = [
            (1, "1-14 dias", etapas[1]),
            (2, "15-29 dias", etapas[2]),
            (3, "30-44 dias", etapas[3]),
            (4, "45-60 dias", etapas[4]),
            (5, "Mais de 60 dias", etapas[5])
        ]
        
        f.write(f"{'Etapa':<8} {'Período':<15} {'Quantidade':<12} {'Percentual':<12}\n")
        f.write("-"*80 + "\n")
        
        for etapa, periodo, quantidade in etapas_info:
            percentual = (quantidade / total_clientes * 100) if total_clientes > 0 else 0
            f.write(f"Etapa {etapa:<3} {periodo:<15} {quantidade:>8,}     {percentual:>8.1f}%\n")
        
        f.write("-"*80 + "\n")
        
        # Análise adicional
        clientes_ativos = etapas[1] + etapas[2]
        clientes_em_risco = etapas[3] + etapas[4]
        clientes_inativos = etapas[5]
        
        f.write("\nANÁLISE POR CATEGORIA:\n")
        f.write("-"*50 + "\n")
        f.write(f"Clientes Ativos (1-29 dias):     {clientes_ativos:>6,} ({(clientes_ativos/total_clientes*100):>5.1f}%)\n")
        f.write(f"Clientes em Risco (30-60 dias):  {clientes_em_risco:>6,} ({(clientes_em_risco/total_clientes*100):>5.1f}%)\n")
        f.write(f"Clientes Inativos (+60 dias):    {clientes_inativos:>6,} ({(clientes_inativos/total_clientes*100):>5.1f}%)\n")
        
        f.write("\n" + "="*80 + "\n")
    
    print("Relatório salvo como 'relatorio_clientes_etapas.txt'")

def main():
    """Função principal"""
    print("Relatório de Clientes por Etapa - Baseado na Data de Venda")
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
            print("Nenhum dado de venda encontrado.")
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
        
        # Salvar relatório em arquivo
        salvar_relatorio_arquivo(etapas)
        
        print("\nProcesso concluído com sucesso!")
        
    except Exception as e:
        print(f"Erro durante o processamento: {e}")
    
    finally:
        conn.close()
        print("Conexão fechada")

if __name__ == "__main__":
    main()








