# ============================================================================
# VIEWS PARA INSIGHTS DO BANCO POSTGRESQL
# ============================================================================

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime, timedelta
import psycopg2
import psycopg2.extras
import json
import traceback
import logging

# Setup logger
logger = logging.getLogger(__name__)

# Configurações do banco PostgreSQL
DB_CONFIG_POSTGRES = {
    'dbname': 'web_driver',
    'user': 'admin',
    'password': 'qualidade@trunks.57',
    'host': '187.62.153.52',
    'port': '5432'
}

def conectar_banco_postgres():
    """Conecta ao banco PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG_POSTGRES)
        return conn
    except Exception as e:
        logger.error(f"Erro ao conectar ao PostgreSQL: {str(e)}")
        return None

def obter_insights_gerais():
    """Obtém insights gerais do banco"""
    conn = conectar_banco_postgres()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Informações gerais
        cursor.execute("SELECT version();")
        version = cursor.fetchone()['version']
        
        # Total de registros
        cursor.execute("SELECT COUNT(*) as total FROM cliente_servico;")
        total_clientes = cursor.fetchone()['total']
        
        # Período dos dados
        cursor.execute("""
            SELECT 
                MIN(data_cadastro) as primeiro,
                MAX(data_cadastro) as ultimo
            FROM cliente_servico;
        """)
        periodo = cursor.fetchone()
        
        # Valores financeiros
        cursor.execute("""
            SELECT 
                MIN(valor) as menor_valor,
                MAX(valor) as maior_valor,
                AVG(valor) as valor_medio,
                SUM(valor) as valor_total
            FROM cliente_servico;
        """)
        valores = cursor.fetchone()
        
        # Origens
        cursor.execute("""
            SELECT origem, COUNT(*) as qtd, AVG(valor) as valor_medio
            FROM cliente_servico 
            GROUP BY origem 
            ORDER BY qtd DESC;
        """)
        origens = cursor.fetchall()
        
        # Calcular percentuais para origens
        for origem in origens:
            origem['percentual'] = round((origem['qtd'] / total_clientes) * 100, 1) if total_clientes > 0 else 0
            origem['valor_total'] = origem['qtd'] * origem['valor_medio']
        
        # Tipos de cobrança
        cursor.execute("""
            SELECT tipo_cobranca, COUNT(*) as qtd
            FROM cliente_servico 
            GROUP BY tipo_cobranca 
            ORDER BY qtd DESC;
        """)
        cobrancas = cursor.fetchall()
        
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
            LIMIT 10;
        """)
        ultimos = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return {
            'version': version,
            'total_clientes': total_clientes,
            'periodo': periodo,
            'valores': valores,
            'origens': list(origens),
            'cobrancas': list(cobrancas),
            'ultimos': list(ultimos)
        }
        
    except Exception as e:
        logger.error(f"Erro ao obter insights gerais: {str(e)}")
        if conn:
            conn.close()
        return None

def obter_insights_temporais():
    """Obtém insights temporais do banco"""
    conn = conectar_banco_postgres()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Cadastros por mês
        cursor.execute("""
            SELECT 
                DATE_TRUNC('month', data_cadastro) as mes,
                COUNT(*) as quantidade,
                SUM(valor) as valor_total,
                AVG(valor) as valor_medio
            FROM cliente_servico 
            GROUP BY DATE_TRUNC('month', data_cadastro)
            ORDER BY mes DESC
            LIMIT 12;
        """)
        por_mes = cursor.fetchall()
        
        # Cadastros por dia (últimos 30 dias)
        cursor.execute("""
            SELECT 
                DATE(data_cadastro) as dia,
                COUNT(*) as quantidade,
                SUM(valor) as valor_total
            FROM cliente_servico 
            WHERE data_cadastro >= CURRENT_DATE - INTERVAL '30 days'
            GROUP BY DATE(data_cadastro)
            ORDER BY dia DESC;
        """)
        por_dia = cursor.fetchall()
        
        # Cadastros por dia da semana
        cursor.execute("""
            SELECT 
                EXTRACT(DOW FROM data_cadastro) as dia_semana,
                CASE EXTRACT(DOW FROM data_cadastro)
                    WHEN 0 THEN 'Domingo'
                    WHEN 1 THEN 'Segunda'
                    WHEN 2 THEN 'Terça'
                    WHEN 3 THEN 'Quarta'
                    WHEN 4 THEN 'Quinta'
                    WHEN 5 THEN 'Sexta'
                    WHEN 6 THEN 'Sábado'
                END as nome_dia,
                COUNT(*) as quantidade,
                AVG(valor) as valor_medio
            FROM cliente_servico 
            GROUP BY EXTRACT(DOW FROM data_cadastro)
            ORDER BY dia_semana;
        """)
        por_dia_semana = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return {
            'por_mes': list(por_mes),
            'por_dia': list(por_dia),
            'por_dia_semana': list(por_dia_semana)
        }
        
    except Exception as e:
        logger.error(f"Erro ao obter insights temporais: {str(e)}")
        if conn:
            conn.close()
        return None

def obter_insights_financeiros():
    """Obtém insights financeiros do banco"""
    conn = conectar_banco_postgres()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Distribuição de valores
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN valor < 50 THEN '0-50'
                    WHEN valor < 100 THEN '50-100'
                    WHEN valor < 200 THEN '100-200'
                    WHEN valor < 500 THEN '200-500'
                    WHEN valor < 1000 THEN '500-1000'
                    ELSE '1000+'
                END as faixa_valor,
                COUNT(*) as quantidade,
                AVG(valor) as valor_medio
            FROM cliente_servico 
            GROUP BY 
                CASE 
                    WHEN valor < 50 THEN '0-50'
                    WHEN valor < 100 THEN '50-100'
                    WHEN valor < 200 THEN '100-200'
                    WHEN valor < 500 THEN '200-500'
                    WHEN valor < 1000 THEN '500-1000'
                    ELSE '1000+'
                END
            ORDER BY MIN(valor);
        """)
        faixas_valor = cursor.fetchall()
        
        # Calcular percentuais para faixas de valor
        total_clientes = sum(faixa['quantidade'] for faixa in faixas_valor)
        for faixa in faixas_valor:
            faixa['percentual'] = round((faixa['quantidade'] / total_clientes) * 100, 1) if total_clientes > 0 else 0
        
        # Top 10 clientes por valor
        cursor.execute("""
            SELECT 
                id_cliente,
                valor,
                data_cadastro,
                origem
            FROM cliente_servico 
            ORDER BY valor DESC 
            LIMIT 10;
        """)
        top_clientes = cursor.fetchall()
        
        # Estatísticas por origem
        cursor.execute("""
            SELECT 
                origem,
                COUNT(*) as quantidade,
                SUM(valor) as valor_total,
                AVG(valor) as valor_medio,
                MIN(valor) as valor_min,
                MAX(valor) as valor_max
            FROM cliente_servico 
            GROUP BY origem
            ORDER BY valor_total DESC;
        """)
        stats_origem = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return {
            'faixas_valor': list(faixas_valor),
            'top_clientes': list(top_clientes),
            'stats_origem': list(stats_origem)
        }
        
    except Exception as e:
        logger.error(f"Erro ao obter insights financeiros: {str(e)}")
        if conn:
            conn.close()
        return None

def obter_insights_clientes_etapas():
    """Obtém insights de clientes por etapa baseado na data de venda"""
    conn = conectar_banco_postgres()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Query para buscar dados de vendas da tabela cliente_servico
        cursor.execute("""
            SELECT data_venda, COUNT(*) as quantidade
            FROM cliente_servico 
            WHERE data_venda IS NOT NULL
            GROUP BY data_venda
            ORDER BY data_venda
        """)
        dados_vendas = cursor.fetchall()
        
        if not dados_vendas:
            cursor.close()
            conn.close()
            return None
        
        # Processar dados por etapas - Nova estrutura: 7, 30, 60, 90 dias
        hoje = datetime.now().date()
        etapas = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}  # 5 etapas: 7, 30, 60, 90, 90+ dias
        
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
            
            # Classificar em etapa baseado nos novos critérios (7, 30, 60, 90+ dias)
            if dias_venda <= 7:
                etapa = 1  # 0-7 dias
            elif dias_venda <= 30:
                etapa = 2  # 8-30 dias  
            elif dias_venda <= 60:
                etapa = 3  # 31-60 dias
            elif dias_venda <= 90:
                etapa = 4  # 61-90 dias
            else:
                etapa = 5  # 91+ dias
            
            etapas[etapa] += quantidade
        
        # Calcular totais e percentuais
        total_clientes = sum(etapas.values())
        etapas_info = []
        
        etapas_labels = [
            (1, "0-7 dias", etapas[1]),
            (2, "8-30 dias", etapas[2]),
            (3, "31-60 dias", etapas[3]),
            (4, "61-90 dias", etapas[4]),
            (5, "91+ dias", etapas[5])
        ]
        
        for etapa, periodo, quantidade in etapas_labels:
            percentual = (quantidade / total_clientes * 100) if total_clientes > 0 else 0
            etapas_info.append({
                'etapa': etapa,
                'periodo': periodo,
                'quantidade': quantidade,
                'percentual': round(percentual, 1)
            })
        
        # Análise por categorias - Nova estrutura baseada nas 5 etapas (4 para funil + 1 adicional)
        etapa_7_dias = etapas[1]   # 0-7 dias - ATENDIMENTOS
        etapa_30_dias = etapas[2]  # 8-30 dias - LEADS  
        etapa_60_dias = etapas[3]  # 31-60 dias - PROSPECTOS
        etapa_90_dias = etapas[4]  # 61-90 dias - VENDAS
        etapa_91_mais = etapas[5]  # 91+ dias - PÓS-VENDA
        
        categorias = [
            {
                'nome': 'Atendimentos',
                'periodo': '0-7 dias',
                'quantidade': etapa_7_dias,
                'percentual': round((etapa_7_dias / total_clientes * 100), 1) if total_clientes > 0 else 0,
                'cor': '#6B7280'
            },
            {
                'nome': 'Leads',
                'periodo': '8-30 dias',
                'quantidade': etapa_30_dias,
                'percentual': round((etapa_30_dias / total_clientes * 100), 1) if total_clientes > 0 else 0,
                'cor': '#334155'
            },
            {
                'nome': 'Prospectos',
                'periodo': '31-60 dias',
                'quantidade': etapa_60_dias,
                'percentual': round((etapa_60_dias / total_clientes * 100), 1) if total_clientes > 0 else 0,
                'cor': '#E5E7EB'
            },
            {
                'nome': 'Vendas',
                'periodo': '61-90 dias',
                'quantidade': etapa_90_dias,
                'percentual': round((etapa_90_dias / total_clientes * 100), 1) if total_clientes > 0 else 0,
                'cor': '#F3F4F6'
            },
            {
                'nome': 'Pós-Venda',
                'periodo': '91+ dias',
                'quantidade': etapa_91_mais,
                'percentual': round((etapa_91_mais / total_clientes * 100), 1) if total_clientes > 0 else 0,
                'cor': '#9CA3AF'
            }
        ]
        
        cursor.close()
        conn.close()
        
        return {
            'etapas': etapas_info,
            'categorias': categorias,
            'total_clientes': total_clientes,
            'data_analise': hoje.strftime('%d/%m/%Y')
        }
        
    except Exception as e:
        logger.error(f"Erro ao obter insights de clientes por etapa: {str(e)}")
        if conn:
            conn.close()
        return None

@login_required
def insights_banco_view(request):
    """View principal para insights do banco"""
    try:
        # Obter todos os insights
        insights_gerais = obter_insights_gerais()
        insights_temporais = obter_insights_temporais()
        insights_financeiros = obter_insights_financeiros()
        insights_etapas = obter_insights_clientes_etapas()
        
        context = {
            'insights_gerais': insights_gerais,
            'insights_temporais': insights_temporais,
            'insights_financeiros': insights_financeiros,
            'insights_etapas': insights_etapas,
            'page_title': 'Insights do Banco PostgreSQL',
            'breadcrumb': [
                {'name': 'Dashboard', 'url': '/'},
                {'name': 'Insights Banco', 'url': '#'}
            ]
        }
        
        return render(request, 'vendas_web/insights_banco.html', context)
        
    except Exception as e:
        logger.error(f"Erro na view insights_banco: {str(e)}")
        context = {
            'error': f"Erro ao carregar insights: {str(e)}",
            'page_title': 'Erro - Insights do Banco',
        }
        return render(request, 'vendas_web/insights_banco.html', context)

@login_required
@require_http_methods(["GET"])
def api_insights_banco(request):
    """API para obter insights do banco em JSON"""
    try:
        insights_gerais = obter_insights_gerais()
        insights_temporais = obter_insights_temporais()
        insights_financeiros = obter_insights_financeiros()
        
        return JsonResponse({
            'success': True,
            'data': {
                'gerais': insights_gerais,
                'temporais': insights_temporais,
                'financeiros': insights_financeiros
            }
        })
        
    except Exception as e:
        logger.error(f"Erro na API insights_banco: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["GET"])
def api_insights_banco_temporais(request):
    """API para obter insights temporais do banco"""
    try:
        insights_temporais = obter_insights_temporais()
        
        return JsonResponse({
            'success': True,
            'data': insights_temporais
        })
        
    except Exception as e:
        logger.error(f"Erro na API insights temporais: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["GET"])
def api_insights_banco_financeiros(request):
    """API para obter insights financeiros do banco"""
    try:
        insights_financeiros = obter_insights_financeiros()
        
        return JsonResponse({
            'success': True,
            'data': insights_financeiros
        })
        
    except Exception as e:
        logger.error(f"Erro na API insights financeiros: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["GET"])
def api_insights_banco_etapas(request):
    """API para obter insights de clientes por etapa"""
    try:
        insights_etapas = obter_insights_clientes_etapas()
        
        return JsonResponse({
            'success': True,
            'data': insights_etapas
        })
        
    except Exception as e:
        logger.error(f"Erro na API insights etapas: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })
