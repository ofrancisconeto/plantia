from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from app.models import Fazenda, Produtor, ChatConversa, ChatMensagem, ChatFeedback
from app.services.openai_service import openai_service
from django.http import JsonResponse
from datetime import datetime, date
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
import requests
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.contrib import messages
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from io import BytesIO
import re
import logging
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from io import BytesIO
import time
from .models import Safra, Talhao, Variedade, FotoTalhao

# Create your views here.

def landing(request):
    return render(request, 'landing.html')

def entrar(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
    return render(request, 'entrar.html')

def cadastrar(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is None:
            user = User.objects.create_user(username=username, password=password)
            user.save() 
            return redirect('entrar')
    return render(request, 'cadastrar.html')

def sair(request):
    logout(request)
    return redirect('landing')

@login_required(login_url='entrar')
def index(request):
    dados = Produtor.objects.filter(usuario=request.user)
    return render(request, 'index.html', {'dados': dados})


@login_required(login_url='entrar')
def adicionar_produtor(request):
    if request.method == 'POST':
        nome_produtor = request.POST.get('nome_produtor')
        telefone = request.POST.get('telefone')
        email = request.POST.get('email')
        cpf = request.POST.get('cpf')
        cnpj = request.POST.get('cnpj')
        produtor = Produtor(
            nome_produtor=nome_produtor,
            telefone=telefone,
            email=email,
            cpf=cpf,
            cnpj=cnpj,
            usuario=request.user
        )
        produtor.save()
        return redirect('index')
    return render(request, 'adicionar_produtor.html')

def adicionar_fazenda(request, id):
        produtor = Produtor.objects.get(id=id, usuario=request.user)
        if request.method == 'POST':
            nome_fazenda = request.POST.get('nome_fazenda')
            hectares = request.POST.get('hectares')
            hectares_plantados = request.POST.get('hectares_plantados')
            status_safra = request.POST.get('status_safra')
            data_ultima_visita = request.POST.get('data_ultima_visita')
            data_proxima_visita = request.POST.get('data_proxima_visita')
            estado = request.POST.get('estado')
            cidade = request.POST.get('cidade')
            coordenadas = request.POST.get('coordenadas')
            cultura_principal = request.POST.get('cultura_principal')
            fazenda = Fazenda(
                nome_fazenda=nome_fazenda,
                hectares=hectares,
                hectares_plantados=hectares_plantados,
                status_safra=status_safra,
                data_ultima_visita=data_ultima_visita,
                data_proxima_visita=data_proxima_visita,
                estado=estado,
                cidade=cidade,
                coordenadas=coordenadas,
                cultura_principal=cultura_principal,
                produtor=produtor
            )
            fazenda.save()
            return redirect('ver_detalhes', id=produtor.id)
        return render(request, 'adicionar_fazenda.html', {'produtor': produtor})
    
@login_required(login_url='entrar')
def editar_produtor(request, id):
    dados = Produtor.objects.get(id=id)
    if request.method == 'POST':
        nome_produtor = request.POST.get('nome_produtor')
        telefone = request.POST.get('telefone')
        email = request.POST.get('email')
        cpf = request.POST.get('cpf')
        cnpj = request.POST.get('cnpj')
        dados.nome_produtor = nome_produtor
        dados.telefone = telefone
        dados.email = email
        dados.cpf = cpf
        dados.cnpj = cnpj
        dados.usuario = request.user
        dados.save()
    
        return redirect('index')
    return render(request, 'editar_produtor.html', {'dados': dados})

@login_required(login_url='entrar')
def editar_fazenda(request, id):
    try:
        # Buscar a fazenda, garantindo que pertence ao usuário logado
        fazenda = Fazenda.objects.get(id=id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        # Se a fazenda não existir ou não pertencer ao usuário, redirecionar
        return redirect('index')
    
    if request.method == 'POST':
        # Processar os dados do formulário
        fazenda.nome_fazenda = request.POST.get('nome_fazenda')
        fazenda.hectares = request.POST.get('hectares')
        fazenda.hectares_plantados = request.POST.get('hectares_plantados')
        fazenda.status_safra = request.POST.get('status_safra')
        fazenda.estado = request.POST.get('estado')
        fazenda.cidade = request.POST.get('cidade')
        fazenda.coordenadas = request.POST.get('coordenadas')
        fazenda.cultura_principal = request.POST.get('cultura_principal')
        
        # Processar datas (podem vir vazias)
        data_ultima_visita = request.POST.get('data_ultima_visita')
        if data_ultima_visita:
            fazenda.data_ultima_visita = data_ultima_visita
        else:
            fazenda.data_ultima_visita = None
            
        data_proxima_visita = request.POST.get('data_proxima_visita')
        if data_proxima_visita:
            fazenda.data_proxima_visita = data_proxima_visita
        else:
            fazenda.data_proxima_visita = None
        
        # Salvar as alterações
        fazenda.save()
        
        # Redirecionar para a página de detalhes da fazenda
        return redirect('ver_detalhes_fazenda', id=fazenda.id)
    
    # Se for GET, mostrar o formulário com os dados atuais
    return render(request, 'editar_fazenda.html', {'fazenda': fazenda})

def ver_detalhes(request, id):
    produtor = Produtor.objects.get(id=id, usuario=request.user) 
    fazendas = Fazenda.objects.filter(produtor=id)  
    return render(request, 'ver_detalhes.html', {
        'produtor': produtor,  
        'fazendas': fazendas   
    })

def ver_detalhes_fazenda(request, id):
    dados = Fazenda.objects.filter(id=id, produtor__usuario=request.user)
    if dados.exists():
        fazenda = dados.first()
        cidade = fazenda.cidade
        
        # Calcular área disponível e percentuais
        area_disponivel = fazenda.hectares - fazenda.hectares_plantados
        percentual_plantado = round((fazenda.hectares_plantados / fazenda.hectares) * 100, 1) if fazenda.hectares > 0 else 0
        percentual_disponivel = round((area_disponivel / fazenda.hectares) * 100, 1) if fazenda.hectares > 0 else 0
        
        return render(request, 'ver_detalhes_fazenda.html', {
            'dados': dados,
            'cidade': cidade,
            'area_disponivel': area_disponivel,
            'percentual_plantado': percentual_plantado,
            'percentual_disponivel': percentual_disponivel
        })
    return render(request, 'ver_detalhes_fazenda.html', {'dados': dados})

def excluir_fazenda(request, id):
    fazenda = Fazenda.objects.get(id=id)
    fazenda.delete()
    return redirect(f'index')


def excluir_produtor(request, id):
    dados = Produtor.objects.get(id=id)
    dados.delete()
    return redirect('index')
    
@login_required(login_url='entrar')
def test_openai(request):
    if request.method == 'GET':
        resultado = openai_service.test_connection()
        return JsonResponse(resultado)
    
    return JsonResponse({'error': 'Método não permitido'}, status=405)

def coletar_dados_fazenda(fazenda_id, user):
    """
    Coleta dados completos da fazenda incluindo safras, talhões e variedades
    """
    try:
        fazenda = Fazenda.objects.get(id=fazenda_id, produtor__usuario=user)
        produtor = fazenda.produtor
        
        # === DADOS BÁSICOS DA FAZENDA ===
        dados = {
            'nome_fazenda': fazenda.nome_fazenda,
            'cidade': fazenda.cidade,
            'estado': fazenda.estado,
            'coordenadas': fazenda.coordenadas if fazenda.coordenadas else 'Não informado',
            
            # === DADOS DO PRODUTOR ===
            'nome_produtor': produtor.nome_produtor,
            'telefone': produtor.telefone,
            'email': produtor.email,
            'cpf': produtor.cpf if produtor.cpf else 'Não informado',
            'cnpj': produtor.cnpj if produtor.cnpj else 'Não informado',
            
            # === DADOS PRODUTIVOS BÁSICOS ===
            'hectares': fazenda.hectares,
            'hectares_plantados': fazenda.hectares_plantados,
            'cultura_principal': fazenda.cultura_principal,
            'status_safra': fazenda.status_safra,
            
            # === DATAS E VISITAS ===
            'data_ultima_visita': fazenda.data_ultima_visita.strftime('%d/%m/%Y') if fazenda.data_ultima_visita else 'Não registrada',
            'data_proxima_visita': fazenda.data_proxima_visita.strftime('%d/%m/%Y') if fazenda.data_proxima_visita else 'Não agendada',
        }
        
        # === CÁLCULOS BÁSICOS ===
        if fazenda.hectares > 0:
            dados['percentual_aproveitamento'] = round((fazenda.hectares_plantados / fazenda.hectares) * 100, 1)
        else:
            dados['percentual_aproveitamento'] = 0
            
        dados['hectares_disponiveis'] = fazenda.hectares - fazenda.hectares_plantados

        # === ANÁLISE DAS SAFRAS ===
        safras = fazenda.safras.all().order_by('-data_inicio')
        dados['total_safras'] = safras.count()
        dados['safras_detalhes'] = []
        
        # Estatísticas consolidadas
        total_area_plantada_safras = 0
        total_peso_colhido_geral = 0
        total_talhoes_geral = 0
        total_variedades_geral = 0
        
        for safra in safras:
            # Dados da safra
            safra_dados = {
                'nome': safra.nome,
                'periodo': f"{safra.data_inicio.strftime('%d/%m/%Y')} - {safra.data_fim.strftime('%d/%m/%Y')}",
                'status': safra.get_status_display(),
                'duracao_dias': safra.duracao_safra(),
                'area_total_plantada': safra.area_total_plantada(),
                'peso_total': safra.peso_total_colhido or safra.peso_total_calculado(),
                'produtividade_media': safra.produtividade_media(),
                'total_talhoes': safra.total_talhoes(),
                'total_variedades': safra.total_variedades(),
                'adubacao': safra.adubacao if safra.adubacao else 'Não informada',
            }
            
            # === DETALHES DOS TALHÕES ===
            talhoes = safra.talhoes.all().order_by('nome')
            safra_dados['talhoes'] = []
            
            for talhao in talhoes:
                talhao_dados = {
                    'nome': talhao.nome,
                    'area_hectares': talhao.area_hectares,
                    'variedade_plantada': talhao.variedade_plantada,
                    'data_plantio': talhao.data_plantio.strftime('%d/%m/%Y'),
                    'data_colheita': talhao.data_colheita.strftime('%d/%m/%Y') if talhao.data_colheita else 'Não definida',
                    'populacao': talhao.populacao,
                    'peso_colhido': talhao.peso_colhido if talhao.peso_colhido else 0,
                    'produtividade': talhao.produtividade(),
                    'status_colheita': talhao.status_colheita(),
                    'anotacoes': talhao.anotacoes if talhao.anotacoes else 'Sem anotações',
                    'historico_visitas': talhao.historico_visitas if talhao.historico_visitas else 'Sem histórico'
                }
                safra_dados['talhoes'].append(talhao_dados)
            
            # === DETALHES DAS VARIEDADES ===
            variedades = safra.variedades.all().order_by('cultura_base', 'nome')
            safra_dados['variedades'] = []
            
            for variedade in variedades:
                variedade_dados = {
                    'nome': variedade.nome,
                    'cultura_base': variedade.get_cultura_base_display(),
                    'area_total_plantada': variedade.area_total_plantada,
                    'volume_total_colhido': variedade.volume_total_colhido if variedade.volume_total_colhido else 0,
                    'produtividade': variedade.produtividade(),
                    'total_talhoes_relacionados': variedade.total_talhoes()
                }
                safra_dados['variedades'].append(variedade_dados)
            
            dados['safras_detalhes'].append(safra_dados)
            
            # Somar estatísticas gerais
            total_area_plantada_safras += safra.area_total_plantada()
            if safra.peso_total_colhido:
                total_peso_colhido_geral += safra.peso_total_colhido
            elif safra.peso_total_calculado():
                total_peso_colhido_geral += safra.peso_total_calculado()
            total_talhoes_geral += safra.total_talhoes()
            total_variedades_geral += safra.total_variedades()
        
        # === ESTATÍSTICAS CONSOLIDADAS ===
        dados['estatisticas_consolidadas'] = {
            'total_area_plantada_safras': total_area_plantada_safras,
            'total_peso_colhido_geral': total_peso_colhido_geral,
            'total_talhoes_geral': total_talhoes_geral,
            'total_variedades_geral': total_variedades_geral,
            'produtividade_media_geral': round((total_peso_colhido_geral / total_area_plantada_safras) / 60, 2) if total_area_plantada_safras > 0 and total_peso_colhido_geral > 0 else 0
        }

        # === ANÁLISES AVANÇADAS ===
        
        # Safra mais produtiva
        safra_mais_produtiva = None
        maior_produtividade = 0
        for safra_det in dados['safras_detalhes']:
            if safra_det['produtividade_media'] > maior_produtividade:
                maior_produtividade = safra_det['produtividade_media']
                safra_mais_produtiva = safra_det['nome']
        
        dados['safra_mais_produtiva'] = safra_mais_produtiva
        dados['maior_produtividade'] = maior_produtividade
        
        # Variedade mais utilizada
        variedades_count = {}
        for safra_det in dados['safras_detalhes']:
            for variedade in safra_det['variedades']:
                cultura = variedade['cultura_base']
                if cultura in variedades_count:
                    variedades_count[cultura] += variedade['area_total_plantada']
                else:
                    variedades_count[cultura] = variedade['area_total_plantada']
        
        if variedades_count:
            cultura_predominante = max(variedades_count, key=variedades_count.get)
            dados['cultura_predominante'] = cultura_predominante
            dados['area_cultura_predominante'] = variedades_count[cultura_predominante]
        else:
            dados['cultura_predominante'] = 'Não definida'
            dados['area_cultura_predominante'] = 0

        # === DATAS E STATUS ===
        if fazenda.data_ultima_visita:
            dias_ultima_visita = (date.today() - fazenda.data_ultima_visita).days
            dados['dias_ultima_visita'] = dias_ultima_visita
            
            if dias_ultima_visita <= 30:
                dados['status_ultima_visita'] = 'Recente'
            elif dias_ultima_visita <= 60:
                dados['status_ultima_visita'] = 'Moderado'
            else:
                dados['status_ultima_visita'] = 'Atrasada'
        else:
            dados['dias_ultima_visita'] = 'N/A'
            dados['status_ultima_visita'] = 'Sem registro'

        # === CLASSIFICAÇÕES ===
        if fazenda.hectares <= 10:
            dados['classificacao_tamanho'] = 'Pequena propriedade'
        elif fazenda.hectares <= 50:
            dados['classificacao_tamanho'] = 'Média propriedade'
        elif fazenda.hectares <= 200:
            dados['classificacao_tamanho'] = 'Grande propriedade'
        else:
            dados['classificacao_tamanho'] = 'Latifúndio'

        if dados['percentual_aproveitamento'] >= 80:
            dados['eficiencia_aproveitamento'] = 'Excelente'
        elif dados['percentual_aproveitamento'] >= 60:
            dados['eficiencia_aproveitamento'] = 'Boa'
        elif dados['percentual_aproveitamento'] >= 40:
            dados['eficiencia_aproveitamento'] = 'Regular'
        else:
            dados['eficiencia_aproveitamento'] = 'Baixa'

        # === METADADOS ===
        dados['data_relatorio'] = datetime.now().strftime('%d/%m/%Y às %H:%M')
        
        return dados
        
    except Fazenda.DoesNotExist:
        return None
    except Exception as e:
        print(f"Erro ao coletar dados da fazenda: {str(e)}")
        return None

def obter_info_cultura(cultura):

    culturas_info = {
        'soja': {
            'ciclo_medio': '90-120 dias',
            'epoca_plantio': 'Setembro a Dezembro',
            'epoca_colheita': 'Janeiro a Maio',
            'produtividade_media': '50-60 sc/ha',
            'cuidados_especiais': 'Controle de pragas (lagarta, percevejo)',
        },
        'milho': {
            'ciclo_medio': '120-150 dias',
            'epoca_plantio': 'Setembro a Janeiro',
            'epoca_colheita': 'Janeiro a Julho',
            'produtividade_media': '180-250 sc/ha',
            'cuidados_especiais': 'Irrigação adequada e controle de cigarrinha',
        },
        'algodão': {
            'ciclo_medio': '180-200 dias',
            'epoca_plantio': 'Outubro a Dezembro',
            'epoca_colheita': 'Junho a Setembro',
            'produtividade_media': '250-300 @/ha',
            'cuidados_especiais': 'Manejo integrado de pragas (bicudo)',
        },
        'cana-de-açúcar': {
            'ciclo_medio': '12-18 meses',
            'epoca_plantio': 'Fevereiro a Maio',
            'epoca_colheita': 'Maio a Novembro',
            'produtividade_media': '80-120 t/ha',
            'cuidados_especiais': 'Controle de broca e irrigação',
        },
        'café': {
            'ciclo_medio': 'Perene',
            'epoca_plantio': 'Outubro a Março',
            'epoca_colheita': 'Maio a Setembro',
            'produtividade_media': '25-40 sc/ha',
            'cuidados_especiais': 'Poda, adubação e controle de ferrugem',
        }
    }
    
    cultura_lower = cultura.lower() if cultura else ''
    
    # Buscar informações da cultura
    for key, info in culturas_info.items():
        if key in cultura_lower:
            return {
                'cultura_ciclo': info['ciclo_medio'],
                'cultura_plantio': info['epoca_plantio'],
                'cultura_colheita': info['epoca_colheita'],
                'cultura_produtividade': info['produtividade_media'],
                'cultura_cuidados': info['cuidados_especiais'],
                'cultura_encontrada': True
            }
    
    # Cultura não encontrada no banco de dados
    return {
        'cultura_ciclo': 'Consultar técnico especializado',
        'cultura_plantio': 'Varia conforme região',
        'cultura_colheita': 'Varia conforme variedade',
        'cultura_produtividade': 'Dados não disponíveis',
        'cultura_cuidados': 'Seguir orientações técnicas',
        'cultura_encontrada': False
    }
    
    
@login_required(login_url='entrar')
def gerar_relatorio_view(request, id):
    """
    View para gerar e exibir relatório customizado
    """
    try:
        fazenda = Fazenda.objects.get(id=id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    # Parâmetros de customização via GET
    tipo_relatorio = request.GET.get('tipo', 'completo')  # completo, resumido, tecnico
    foco = request.GET.get('foco', 'geral')  # geral, produtividade, sustentabilidade, economia
    tom = request.GET.get('tom', 'formal')  # formal, casual, tecnico_avancado
    
    # Coletar dados
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    
    if not dados_fazenda:
        messages.error(request, 'Erro ao coletar dados da fazenda.')
        return redirect('ver_detalhes_fazenda', id=id)
    
    # Verificar cache com parâmetros
    cache_key = f'relatorio_{fazenda.id}_{tipo_relatorio}_{foco}_{tom}'
    relatorio_existente = cache.get(cache_key)
    
    if relatorio_existente and not request.GET.get('forcar'):
        context = {
            'fazenda': fazenda,
            'dados_fazenda': dados_fazenda,
            'relatorio': relatorio_existente['conteudo'],
            'data_geracao': relatorio_existente['data_geracao'],
            'status': 'cache',
            'tipo_relatorio': tipo_relatorio,
            'foco': foco,
            'tom': tom,
        }
    else:
        # Gerar relatório customizado
        resultado = openai_service.gerar_relatorio_customizado(
            dados_fazenda, 
            tipo_relatorio=tipo_relatorio,
            foco=foco,
            tom=tom
        )
        
        if resultado['success']:
            # Salvar no cache
            cache_data = {
                'conteudo': resultado['relatorio'],
                'data_geracao': datetime.now().strftime('%d/%m/%Y às %H:%M'),
                'tokens_usados': resultado.get('tokens_used', 0)
            }
            cache.set(cache_key, cache_data, 24 * 60 * 60)
            
            context = {
                'fazenda': fazenda,
                'dados_fazenda': dados_fazenda,
                'relatorio': resultado['relatorio'],
                'data_geracao': datetime.now().strftime('%d/%m/%Y às %H:%M'),
                'status': 'novo',
                'tipo_relatorio': tipo_relatorio,
                'foco': foco,
                'tom': tom,
                'tokens_usados': resultado.get('tokens_used', 0),
            }
        else:
            messages.error(request, f'Erro ao gerar relatório: {resultado["error"]}')
            return redirect('ver_detalhes_fazenda', id=id)
    
    return render(request, 'relatorio_fazenda.html', context)

@login_required(login_url='entrar')
def download_relatorio_pdf(request, id):
    """
    Gera PDF REAL usando ReportLab
    """
    try:
        fazenda = Fazenda.objects.get(id=id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    # Coletar dados
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    resultado = openai_service.gerar_relatorio_fazenda(dados_fazenda)
    
    if not resultado['success']:
        messages.error(request, f'Erro ao gerar relatório: {resultado["error"]}')
        return redirect('ver_detalhes_fazenda', id=id)
    
    # Criar PDF em memória
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2*cm,
        bottomMargin=2*cm,
        leftMargin=2*cm,
        rightMargin=2*cm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=colors.Color(0.02, 0.58, 0.41),  # Verde PlantIA
        spaceAfter=20,
        alignment=TA_CENTER
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.Color(0.06, 0.72, 0.51),
        spaceBefore=15,
        spaceAfter=10
    )
    
    # Conteúdo do PDF
    story = []
    
    # Cabeçalho
    story.append(Paragraph("🌿 PlantIA", title_style))
    story.append(Paragraph("Relatório Agronômico Inteligente", styles['Heading4']))
    story.append(Spacer(1, 20))
    
    # Informações da fazenda
    story.append(Paragraph("📊 Informações da Propriedade", subtitle_style))
    
    info_text = f"""
    <b>Fazenda:</b> {fazenda.nome_fazenda}<br/>
    <b>Produtor:</b> {fazenda.produtor.nome_produtor}<br/>
    <b>Localização:</b> {dados_fazenda['cidade']}, {dados_fazenda['estado']}<br/>
    <b>Área Total:</b> {dados_fazenda['hectares']} hectares<br/>
    <b>Área Plantada:</b> {dados_fazenda['hectares_plantados']} hectares<br/>
    <b>Cultura:</b> {dados_fazenda['cultura_principal']}<br/>
    <b>Aproveitamento:</b> {dados_fazenda['percentual_aproveitamento']}%<br/>
    <b>Data:</b> {datetime.now().strftime('%d/%m/%Y às %H:%M')}
    """
    
    story.append(Paragraph(info_text, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Relatório principal
    story.append(Paragraph("🤖 Análise Inteligente", subtitle_style))
    
    # Converter relatório para PDF
    relatorio_paragrafos = resultado['relatorio'].split('\n\n')
    for paragrafo in relatorio_paragrafos:
        if paragrafo.strip():
            paragrafo_limpo = paragrafo.replace('**', '').replace('*', '')
            story.append(Paragraph(paragrafo_limpo, styles['Normal']))
            story.append(Spacer(1, 10))
    
    # Rodapé
    story.append(Spacer(1, 30))
    footer_text = f"""
    <b>PlantIA - Sistema de Gestão Agrícola</b><br/>
    Relatório gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}<br/>
    Tokens utilizados: {resultado.get('tokens_used', 'N/A')}
    """
    story.append(Paragraph(footer_text, styles['Normal']))
    
    # Construir PDF
    doc.build(story)
    buffer.seek(0)
    
    # Resposta HTTP
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    filename = f"relatorio_{fazenda.nome_fazenda}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response



def create_pdf_relatorio(buffer, fazenda, dados_fazenda, relatorio_texto, tipo, foco, tom):
    """
    Cria PDF profissional do relatório
    """
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2*cm,
        bottomMargin=2*cm,
        leftMargin=2*cm,
        rightMargin=2*cm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Estilos customizados
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=colors.Color(0.02, 0.58, 0.41),  # Verde PlantIA
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.Color(0.06, 0.72, 0.51),
        spaceBefore=20,
        spaceAfter=12
    )
    
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading3'],
        fontSize=14,
        textColor=colors.Color(0.02, 0.58, 0.41),
        spaceBefore=15,
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_JUSTIFY,
        spaceAfter=12,
        leading=14
    )
    
    # Conteúdo do PDF
    story = []
    
    # 1. CABEÇALHO
    story.append(Paragraph("🌿 PlantIA", title_style))
    story.append(Paragraph("Relatório Agronômico Inteligente", styles['Heading4']))
    story.append(Spacer(1, 20))
    
    # 2. INFORMAÇÕES DA FAZENDA
    fazenda_info = [
        ['Fazenda:', fazenda.nome_fazenda],
        ['Produtor:', fazenda.produtor.nome_produtor],
        ['Localização:', f"{dados_fazenda['cidade']}, {dados_fazenda['estado']}"],
        ['Data:', datetime.now().strftime('%d/%m/%Y às %H:%M')],
        ['Tipo:', tipo.title()],
        ['Foco:', foco.title()],
        ['Tom:', tom.replace('_', ' ').title()]
    ]
    
    info_table = Table(fazenda_info, colWidths=[4*cm, 12*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.95, 0.95, 0.95)),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.Color(0.02, 0.58, 0.41)),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.Color(0.98, 0.98, 0.98)])
    ]))
    
    story.append(info_table)
    story.append(Spacer(1, 30))
    
    # 3. DADOS TÉCNICOS
    story.append(Paragraph("📊 Dados da Propriedade", subtitle_style))
    
    dados_tecnicos = [
        ['Área Total', f"{dados_fazenda['hectares']} hectares"],
        ['Área Plantada', f"{dados_fazenda['hectares_plantados']} hectares"],
        ['Área Disponível', f"{dados_fazenda['hectares_disponiveis']} hectares"],
        ['Aproveitamento', f"{dados_fazenda['percentual_aproveitamento']}%"],
        ['Cultura Principal', dados_fazenda['cultura_principal']],
        ['Status da Safra', dados_fazenda['status_safra']],
        ['Classificação', dados_fazenda['classificacao_tamanho']],
        ['Eficiência', dados_fazenda['eficiencia_aproveitamento']]
    ]
    
    dados_table = Table(dados_tecnicos, colWidths=[6*cm, 10*cm])
    dados_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.02, 0.58, 0.41)),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.02, 0.58, 0.41)),
        ('ROWBACKGROUNDS', (1, 0), (1, -1), [colors.white, colors.Color(0.98, 0.98, 0.98)])
    ]))
    
    story.append(dados_table)
    story.append(Spacer(1, 30))
    
    # 4. RELATÓRIO PRINCIPAL
    story.append(Paragraph("🤖 Análise Inteligente", subtitle_style))
    
    relatorio_formatado = format_text_for_pdf(relatorio_texto, header_style, body_style)
    
    for elemento in relatorio_formatado:
        story.append(elemento)
        story.append(Spacer(1, 12))
    
    # 5. RODAPÉ
    story.append(Spacer(1, 30))
    story.append(Paragraph("─" * 80, styles['Normal']))
    story.append(Spacer(1, 10))
    
    footer_text = f"""
    <b>PlantIA - Sistema de Gestão Agrícola Inteligente</b><br/>
    Relatório gerado automaticamente em {datetime.now().strftime('%d/%m/%Y às %H:%M')}<br/>
    Fazenda: {fazenda.nome_fazenda} | Produtor: {fazenda.produtor.nome_produtor}<br/>
    Tokens utilizados: {resultado.get('tokens_used', 'N/A')} | Modelo: GPT-4
    """
    
    story.append(Paragraph(footer_text, ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )))
    
    # Construir PDF
    doc.build(story)
    return buffer


def format_text_for_pdf(markdown_text, header_style, body_style):
    """
 
    """
    lines = markdown_text.split('\n')
    elements = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        if not line:
            if current_paragraph:
                elements.append(Paragraph(' '.join(current_paragraph), body_style))
                current_paragraph = []
            continue
        
        # Headers
        if line.startswith('# '):
            if current_paragraph:
                elements.append(Paragraph(' '.join(current_paragraph), body_style))
                current_paragraph = []
            elements.append(Paragraph(line[2:], header_style))
        
        elif line.startswith('## '):
            if current_paragraph:
                elements.append(Paragraph(' '.join(current_paragraph), body_style))
                current_paragraph = []
            elements.append(Paragraph(line[3:], header_style))
        
        elif line.startswith('### '):
            if current_paragraph:
                elements.append(Paragraph(' '.join(current_paragraph), body_style))
                current_paragraph = []
            elements.append(Paragraph(line[4:], header_style))
        
        # Lista
        elif line.startswith('- '):
            if current_paragraph:
                elements.append(Paragraph(' '.join(current_paragraph), body_style))
                current_paragraph = []
            elements.append(Paragraph(f"• {line[2:]}", body_style))
        
        # Texto normal
        else:
            # Formatar bold e italic
            line = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
            line = re.sub(r'\*(.*?)\*', r'<i>\1</i>', line)
            current_paragraph.append(line)
    
    # Adicionar último parágrafo
    if current_paragraph:
        elements.append(Paragraph(' '.join(current_paragraph), body_style))
    
    return elements


@login_required(login_url='entrar')
def customizar_relatorio(request, id):
    """
    View para página de customização do relatório
    """
    try:
        fazenda = Fazenda.objects.get(id=id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    
    context = {
        'fazenda': fazenda,
        'dados_fazenda': dados_fazenda,
    }
    
    return render(request, 'customizar_relatorio.html', context)


# openai_service.py - Atualização para customização

class OpenAIService:
    
    def gerar_relatorio_customizado(self, dados_fazenda, tipo_relatorio='completo', foco='geral', tom='formal'):
        """
        Gera relatório customizado baseado nos parâmetros
        """
        try:
            prompt = self._criar_prompt_customizado(dados_fazenda, tipo_relatorio, foco, tom)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": self._get_system_prompt(tom)
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_tokens=self._get_max_tokens(tipo_relatorio),
                temperature=self._get_temperature(tom)
            )
            
            relatorio = response.choices[0].message.content.strip()
            
            return {
                'success': True,
                'relatorio': relatorio,
                'tokens_used': response.usage.total_tokens,
                'model_used': self.model
            }
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório customizado: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'relatorio': None
            }
    
    def _get_system_prompt(self, tom):
        """Define o prompt do sistema baseado no tom"""
        prompts = {
            'formal': "Você é um consultor agrônomo sênior especializado em análise de propriedades rurais. Comunique-se de forma profissional e técnica, usando terminologia específica do agronegócio.",
            
            'casual': "Você é um agrônomo experiente que conversa de forma descontraída mas informativa. Use linguagem acessível e exemplos práticos do dia a dia rural.",
            
            'tecnico_avancado': "Você é um cientista agrícola PhD especializado em sistemas produtivos. Use terminologia científica avançada, dados técnicos detalhados e recomendações baseadas em pesquisas recentes."
        }
        return prompts.get(tom, prompts['formal'])
    
    def _get_max_tokens(self, tipo_relatorio):
        """Define limite de tokens baseado no tipo"""
        tokens = {
            'resumido': 1000,
            'completo': 2500,
            'tecnico': 3500
        }
        return tokens.get(tipo_relatorio, 2000)
    
    def _get_temperature(self, tom):
        """Define criatividade baseada no tom"""
        temps = {
            'formal': 0.3,
            'casual': 0.7,
            'tecnico_avancado': 0.2
        }
        return temps.get(tom, 0.5)
    
    def _criar_prompt_customizado(self, dados, tipo_relatorio, foco, tom):
        """Cria prompt customizado baseado nos parâmetros"""
        
        # Base comum de dados
        dados_base = f"""
=== DADOS DA PROPRIEDADE ===
Nome: {dados.get('nome_fazenda', 'N/A')}
Localização: {dados.get('cidade', 'N/A')}, {dados.get('estado', 'N/A')}
Área Total: {dados.get('hectares', 0)} hectares
Área Plantada: {dados.get('hectares_plantados', 0)} hectares
Cultura: {dados.get('cultura_principal', 'N/A')}
Status: {dados.get('status_safra', 'N/A')}
Aproveitamento: {dados.get('percentual_aproveitamento', 0)}%
Última Visita: {dados.get('data_ultima_visita', 'N/A')}
"""

        # Instruções específicas por tipo
        instrucoes_tipo = {
            'resumido': "Gere um relatório RESUMIDO de máximo 500 palavras com apenas os pontos principais.",
            'completo': "Gere um relatório COMPLETO e detalhado com análise abrangente.",
            'tecnico': "Gere um relatório TÉCNICO AVANÇADO com dados científicos, análises estatísticas e recomendações baseadas em pesquisa."
        }
        
        # Instruções específicas por foco
        instrucoes_foco = {
            'geral': "Análise geral balanceada da propriedade.",
            'produtividade': "FOQUE em produtividade, rendimento por hectare, otimização de produção e melhorias técnicas.",
            'sustentabilidade': "FOQUE em práticas sustentáveis, conservação do solo, biodiversidade e agricultura regenerativa.",
            'economia': "FOQUE em análise econômica, custos, rentabilidade, ROI e viabilidade financeira."
        }
        
        # Formato baseado no tom
        formato_tom = {
            'formal': "Use linguagem formal e técnica. Estruture em seções claras.",
            'casual': "Use linguagem acessível e amigável. Inclua exemplos práticos e dicas úteis.",
            'tecnico_avancado': "Use terminologia científica. Inclua dados estatísticos, referências técnicas e análises quantitativas."
        }
        
        prompt = f"""
{dados_base}

INSTRUÇÕES:
{instrucoes_tipo.get(tipo_relatorio, instrucoes_tipo['completo'])}
{instrucoes_foco.get(foco, instrucoes_foco['geral'])}
{formato_tom.get(tom, formato_tom['formal'])}

ESTRUTURA OBRIGATÓRIA:
1. RESUMO EXECUTIVO
2. ANÁLISE PRINCIPAL (focada em {foco})
3. INDICADORES CHAVE
4. RECOMENDAÇÕES PRÁTICAS
5. PRÓXIMOS PASSOS

Seja específico, prático e baseado nos dados fornecidos.
"""
        
        return prompt.strip()
@login_required(login_url='entrar')
def preview_dados_fazenda(request, id):
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    
    if not dados_fazenda:
        return JsonResponse({
            'error': 'Fazenda não encontrada ou acesso negado'
        }, status=404)
    
    return JsonResponse({
        'success': True,
        'dados': dados_fazenda
    })

def get_weather(request, city):
    try:
        api_key = '1c5c2e2bed1d204e76b9351c11a93ca8'
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=pt_br'
        
        response = requests.get(url)
        response.raise_for_status() 
        
        weather_data = response.json()
        return JsonResponse(weather_data)
    except requests.RequestException as e:
        return JsonResponse({'error': str(e)}, status=500)
    
@login_required(login_url='entrar')
def gerar_relatorio_view(request, id):
    """
    View para gerar e exibir relatório (VERSÃO CORRIGIDA)
    """
    try:
        fazenda = Fazenda.objects.get(id=id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    # Parâmetros de customização via GET
    tipo_relatorio = request.GET.get('tipo', 'completo')
    foco = request.GET.get('foco', 'geral')
    tom = request.GET.get('tom', 'formal')
    
    # Coletar dados
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    
    if not dados_fazenda:
        messages.error(request, 'Erro ao coletar dados da fazenda.')
        return redirect('ver_detalhes_fazenda', id=id)
    
    # Verificar cache com parâmetros
    cache_key = f'relatorio_{fazenda.id}_{tipo_relatorio}_{foco}_{tom}'
    relatorio_existente = cache.get(cache_key) if 'cache' in globals() else None
    
    if relatorio_existente and not request.GET.get('forcar'):
        context = {
            'fazenda': fazenda,
            'dados_fazenda': dados_fazenda,
            'relatorio': relatorio_existente.get('conteudo', ''),
            'data_geracao': relatorio_existente.get('data_geracao', ''),
            'status': 'cache',
            'tipo_relatorio': tipo_relatorio,
            'foco': foco,
            'tom': tom,
        }
    else:
        # USAR A FUNÇÃO QUE JÁ EXISTE
        resultado = openai_service.gerar_relatorio_fazenda(dados_fazenda)
        
        if resultado['success']:
            # Salvar no cache (se disponível)
            try:
                cache_data = {
                    'conteudo': resultado['relatorio'],
                    'data_geracao': datetime.now().strftime('%d/%m/%Y às %H:%M'),
                    'tokens_usados': resultado.get('tokens_used', 0)
                }
                if 'cache' in globals():
                    cache.set(cache_key, cache_data, 24 * 60 * 60)  # 24 horas
            except:
                pass  # Ignorar erro de cache
            
            context = {
                'fazenda': fazenda,
                'dados_fazenda': dados_fazenda,
                'relatorio': resultado['relatorio'],
                'data_geracao': datetime.now().strftime('%d/%m/%Y às %H:%M'),
                'status': 'novo',
                'tipo_relatorio': tipo_relatorio,
                'foco': foco,
                'tom': tom,
                'tokens_usados': resultado.get('tokens_used', 0),
            }
        else:
            messages.error(request, f'Erro ao gerar relatório: {resultado["error"]}')
            return redirect('ver_detalhes_fazenda', id=id)
    
    return render(request, 'relatorio_fazenda.html', context)

@login_required(login_url='entrar')
def download_relatorio(request, id):
    """
    View para download do relatório em HTML/PDF
    """
    try:
        fazenda = Fazenda.objects.get(id=id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    # Gerar relatório
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    resultado = openai_service.gerar_relatorio_fazenda(dados_fazenda)
    
    if not resultado['success']:
        messages.error(request, f'Erro ao gerar relatório: {resultado["error"]}')
        return redirect('ver_detalhes_fazenda', id=id)
    
    # Criar resposta HTTP para download
    response = HttpResponse(content_type='text/html')
    response['Content-Disposition'] = f'attachment; filename="relatorio_{fazenda.nome_fazenda}_{datetime.now().strftime("%Y%m%d")}.html"'
    
    # Template HTML para o relatório
    html_content = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Relatório - {fazenda.nome_fazenda}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
            h1 {{ color: #059669; border-bottom: 2px solid #059669; }}
            h2 {{ color: #10b981; margin-top: 30px; }}
            h3 {{ color: #047857; }}
            .header {{ text-align: center; margin-bottom: 40px; }}
            .meta {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 30px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🌿 PlantIA - Relatório Agronômico</h1>
            <p><strong>Fazenda:</strong> {fazenda.nome_fazenda}</p>
            <p><strong>Gerado em:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
        </div>
        
        <div class="meta">
            <h3>📊 Informações da Propriedade</h3>
            <p><strong>Área Total:</strong> {dados_fazenda['hectares']} hectares</p>
            <p><strong>Área Plantada:</strong> {dados_fazenda['hectares_plantados']} hectares</p>
            <p><strong>Cultura:</strong> {dados_fazenda['cultura_principal']}</p>
            <p><strong>Localização:</strong> {dados_fazenda['cidade']}, {dados_fazenda['estado']}</p>
        </div>
        
        <div class="conteudo">
            {markdown_to_html(resultado['relatorio'])}
        </div>
        
        <footer style="margin-top: 50px; text-align: center; color: #666;">
            <p>Relatório gerado automaticamente pela PlantIA - Sistema de Gestão Agrícola</p>
        </footer>
    </body>
    </html>
    """
    
    response.write(html_content)
    return response


def verificar_relatorio_recente(fazenda):
    """
    Verifica se existe relatório gerado nas últimas 24 horas
    """
    try:
        cache_key = f'relatorio_fazenda_{fazenda.id}'
        relatorio_cache = cache.get(cache_key)
        
        if relatorio_cache:
            data_geracao = relatorio_cache.get('data_geracao')
            if data_geracao:
                if (datetime.now() - data_geracao).hours < 24:
                    return relatorio_cache
        
        return None
    except:
        return None


def salvar_relatorio_cache(fazenda, resultado):
    """
    Salva relatório no cache para evitar regerar constantemente
    """
    try:
        cache_key = f'relatorio_fazenda_{fazenda.id}'
        cache_data = {
            'conteudo': resultado['relatorio'],
            'data_geracao': datetime.now(),
            'tokens_usados': resultado.get('tokens_used', 0),
            'modelo_usado': resultado.get('model_used', 'N/A')
        }
        
        cache.set(cache_key, cache_data, 24 * 60 * 60)
        
    except Exception as e:
        print(f"Erro ao salvar cache: {e}")


def markdown_to_html(markdown_text):
    """
    Converte markdown básico para HTML
    """
    import re
    
    html = markdown_text
    
    # Headers
    html = re.sub(r'^# (.*$)', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.*$)', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.*$)', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    
    # Bold e Italic
    html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
    
    # Listas simples
    html = re.sub(r'^- (.*$)', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'(<li>.*</li>)', r'<ul>\1</ul>', html, flags=re.DOTALL)
    
    # Quebras de linha
    html = html.replace('\n\n', '</p><p>')
    html = html.replace('\n', '<br>')
    
    # Envolver em parágrafos
    if not html.startswith('<h') and not html.startswith('<ul'):
        html = f'<p>{html}</p>'
    
    return html

@login_required(login_url='entrar')
def chat_seu_eduardo(request):
    """
    Página principal do chat com Seu Eduardo
    """
    # Buscar conversa ativa do usuário ou criar nova
    conversa_ativa = ChatConversa.objects.filter(
        usuario=request.user, 
        ativa=True
    ).first()
    
    if not conversa_ativa:
        conversa_ativa = ChatConversa.objects.create(
            usuario=request.user,
            titulo="Nova conversa com Seu Eduardo"
        )
    
    # Buscar mensagens da conversa
    mensagens = conversa_ativa.mensagens.all()
    
    # Coletar contexto das fazendas do usuário
    contexto_usuario = coletar_contexto_usuario(request.user)
    
    context = {
        'conversa': conversa_ativa,
        'mensagens': mensagens,
        'contexto_usuario': contexto_usuario,
        'total_conversas': ChatConversa.objects.filter(usuario=request.user).count(),
    }
    
    return render(request, 'chat_eduardo.html', context)


@login_required(login_url='entrar')
@require_http_methods(["POST"])
def enviar_mensagem_eduardo(request):
    """
    Endpoint AJAX para enviar mensagem e receber resposta do Seu Eduardo
    """
    try:
        # Parse do JSON
        data = json.loads(request.body)
        mensagem_usuario = data.get('mensagem', '').strip()
        
        if not mensagem_usuario:
            return JsonResponse({
                'success': False,
                'error': 'Mensagem não pode estar vazia'
            })
        
        # Buscar ou criar conversa ativa
        conversa = ChatConversa.objects.filter(
            usuario=request.user, 
            ativa=True
        ).first()
        
        if not conversa:
            conversa = ChatConversa.objects.create(
                usuario=request.user,
                titulo=mensagem_usuario[:50]  # Usar primeira mensagem como título
            )
        
        # Salvar mensagem do usuário
        mensagem_user = ChatMensagem.objects.create(
            conversa=conversa,
            tipo='usuario',
            conteudo=mensagem_usuario
        )
        
        # Coletar contexto do usuário
        contexto_usuario = coletar_contexto_usuario(request.user)
        
        # Medir tempo de resposta
        inicio_tempo = time.time()
        
        # Gerar resposta do Seu Eduardo
        resultado = openai_service.chat_seu_eduardo(
            mensagem_usuario, 
            contexto_usuario
        )
        
        tempo_resposta = time.time() - inicio_tempo
        
        if resultado['success']:
            # Salvar resposta do Seu Eduardo
            mensagem_eduardo = ChatMensagem.objects.create(
                conversa=conversa,
                tipo='eduardo',
                conteudo=resultado['resposta'],
                tokens_usados=resultado.get('tokens_used', 0),
                tempo_resposta=tempo_resposta
            )
            
            # Atualizar timestamp da conversa
            conversa.save()  # Triggers auto_now na data_ultima_mensagem
            
            return JsonResponse({
                'success': True,
                'resposta': resultado['resposta'],
                'timestamp': mensagem_eduardo.formato_timestamp(),
                'tokens_usados': resultado.get('tokens_used', 0),
                'tempo_resposta': round(tempo_resposta, 2)
            })
        else:
            # Salvar mensagem de erro do sistema
            mensagem_erro = ChatMensagem.objects.create(
                conversa=conversa,
                tipo='sistema',
                conteudo=f"Erro: {resultado['error']}"
            )
            
            return JsonResponse({
                'success': False,
                'error': resultado['error'],
                'timestamp': mensagem_erro.formato_timestamp()
            })
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Formato de dados inválido'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Erro interno: {str(e)}'
        })


@login_required(login_url='entrar')
def historico_conversas(request):
    """
    Lista todas as conversas do usuário com Seu Eduardo
    """
    conversas = ChatConversa.objects.filter(usuario=request.user)
    
    context = {
        'conversas': conversas,
    }
    
    return render(request, 'historico_chat.html', context)


@login_required(login_url='entrar')
@require_http_methods(["POST"])
def nova_conversa_eduardo(request):
    """
    Inicia uma nova conversa (desativa a atual)
    """
    try:
        # Desativar conversa atual
        ChatConversa.objects.filter(
            usuario=request.user, 
            ativa=True
        ).update(ativa=False)
        
        # Criar nova conversa
        nova_conversa = ChatConversa.objects.create(
            usuario=request.user,
            titulo="Nova conversa com Seu Eduardo"
        )
        
        return JsonResponse({
            'success': True,
            'conversa_id': nova_conversa.id,
            'redirect': True
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@login_required(login_url='entrar')
@require_http_methods(["POST"])
def feedback_mensagem(request):
    """
    Salva feedback (like/dislike) de uma mensagem do Seu Eduardo
    """
    try:
        data = json.loads(request.body)
        mensagem_id = data.get('mensagem_id')
        avaliacao = data.get('avaliacao')  # 'like' ou 'dislike'
        comentario = data.get('comentario', '')
        
        # Validar dados
        if not mensagem_id or avaliacao not in ['like', 'dislike']:
            return JsonResponse({
                'success': False,
                'error': 'Dados inválidos'
            })
        
        # Buscar mensagem
        try:
            mensagem = ChatMensagem.objects.get(
                id=mensagem_id,
                tipo='eduardo',
                conversa__usuario=request.user
            )
        except ChatMensagem.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Mensagem não encontrada'
            })
        
        # Criar ou atualizar feedback
        feedback, created = ChatFeedback.objects.update_or_create(
            mensagem=mensagem,
            usuario=request.user,
            defaults={
                'avaliacao': avaliacao,
                'comentario': comentario
            }
        )
        
        return JsonResponse({
            'success': True,
            'action': 'created' if created else 'updated'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


def coletar_contexto_usuario(user):
    """
    Coleta contexto das fazendas e dados do usuário para o Seu Eduardo
    """
    try:
        # Buscar fazendas do usuário
        fazendas = Fazenda.objects.filter(produtor__usuario=user)
        
        fazendas_contexto = []
        for fazenda in fazendas:
            fazenda_info = {
                'nome': fazenda.nome_fazenda,
                'hectares': fazenda.hectares,
                'hectares_plantados': fazenda.hectares_plantados,
                'cultura': fazenda.cultura_principal,
                'cidade': fazenda.cidade,
                'estado': fazenda.estado,
                'status': fazenda.status_safra,
            }
            fazendas_contexto.append(fazenda_info)
        
        # Contexto principal (da primeira fazenda se houver)
        cidade = fazendas[0].cidade if fazendas.exists() else 'Brasil'
        estado = fazendas[0].estado if fazendas.exists() else ''
        
        contexto = {
            'fazendas': fazendas_contexto,
            'total_fazendas': len(fazendas_contexto),
            'cidade': cidade,
            'estado': estado,
            'data_atual': datetime.now().strftime('%B de %Y'),
            'usuario_nome': user.username,
        }
        
        return contexto
        
    except Exception as e:
        print(f"Erro ao coletar contexto: {e}")
        return {
            'fazendas': [],
            'total_fazendas': 0,
            'cidade': 'Brasil',
            'estado': '',
            'data_atual': datetime.now().strftime('%B de %Y'),
            'usuario_nome': user.username,
        }

@login_required(login_url='entrar')
def listar_safras_fazenda(request, fazenda_id):
    """
    Lista todas as safras de uma fazenda específica
    """
    try:
        fazenda = Fazenda.objects.get(id=fazenda_id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    safras = fazenda.safras.all()
    
    context = {
        'fazenda': fazenda,
        'safras': safras,
        'total_safras': safras.count(),
    }
    
    return render(request, 'listar_safras_fazenda.html', context)


@login_required(login_url='entrar')
def criar_safra(request, fazenda_id):
    """
    Criar nova safra para uma fazenda
    """
    try:
        fazenda = Fazenda.objects.get(id=fazenda_id, produtor__usuario=request.user)
    except Fazenda.DoesNotExist:
        messages.error(request, 'Fazenda não encontrada.')
        return redirect('index')
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        data_inicio = request.POST.get('data_inicio')
        data_fim = request.POST.get('data_fim')
        status = request.POST.get('status', 'planejamento')
        adubacao = request.POST.get('adubacao', '')
        
        # Validações básicas
        if not nome or not data_inicio or not data_fim:
            messages.error(request, 'Nome, data de início e fim são obrigatórios.')
            return render(request, 'criar_safra.html', {'fazenda': fazenda})
        
        # Verificar se nome já existe na fazenda
        if Safra.objects.filter(fazenda=fazenda, nome=nome).exists():
            messages.error(request, f'Já existe uma safra com o nome "{nome}" nesta fazenda.')
            return render(request, 'criar_safra.html', {'fazenda': fazenda})
        
        # Criar safra
        safra = Safra.objects.create(
            fazenda=fazenda,
            nome=nome,
            data_inicio=data_inicio,
            data_fim=data_fim,
            status=status,
            adubacao=adubacao
        )
        
        messages.success(request, f'Safra "{nome}" criada com sucesso!')
        return redirect('detalhes_safra', safra_id=safra.id)
    
    context = {
        'fazenda': fazenda,
        'status_choices': Safra.STATUS_CHOICES,
    }
    
    return render(request, 'criar_safra.html', context)


@login_required(login_url='entrar')
def detalhes_safra(request, safra_id):
    """
    Detalhes completos de uma safra com talhões e variedades
    """
    try:
        safra = Safra.objects.get(id=safra_id, fazenda__produtor__usuario=request.user)
    except Safra.DoesNotExist:
        messages.error(request, 'Safra não encontrada.')
        return redirect('index')
    
    # Buscar dados relacionados
    talhoes = safra.talhoes.all().order_by('nome')
    variedades = safra.variedades.all().order_by('cultura_base', 'nome')
    
    # Estatísticas da safra
    stats = {
        'total_talhoes': talhoes.count(),
        'total_variedades': variedades.count(),
        'area_total': safra.area_total_plantada(),
        'peso_total': safra.peso_total_calculado(),
        'produtividade_media': safra.produtividade_media(),
        'talhoes_colhidos': talhoes.filter(peso_colhido__isnull=False).count(),
        'talhoes_pendentes': talhoes.filter(peso_colhido__isnull=True).count(),
    }
    
    context = {
        'safra': safra,
        'fazenda': safra.fazenda,
        'talhoes': talhoes,
        'variedades': variedades,
        'stats': stats,
    }
    
    return render(request, 'detalhes_safra.html', context)


@login_required(login_url='entrar')
def editar_safra(request, safra_id):
    """
    Editar dados de uma safra
    """
    try:
        safra = Safra.objects.get(id=safra_id, fazenda__produtor__usuario=request.user)
    except Safra.DoesNotExist:
        messages.error(request, 'Safra não encontrada.')
        return redirect('index')
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        data_inicio = request.POST.get('data_inicio')
        data_fim = request.POST.get('data_fim')
        status = request.POST.get('status')
        adubacao = request.POST.get('adubacao', '')
        peso_total_colhido = request.POST.get('peso_total_colhido')
        
        # Validações
        if not nome or not data_inicio or not data_fim:
            messages.error(request, 'Nome, data de início e fim são obrigatórios.')
            return render(request, 'editar_safra.html', {
                'safra': safra, 
                'status_choices': Safra.STATUS_CHOICES
            })
        
        # Verificar nome único (exceto a própria safra)
        if Safra.objects.filter(
            fazenda=safra.fazenda, 
            nome=nome
        ).exclude(id=safra.id).exists():
            messages.error(request, f'Já existe outra safra com o nome "{nome}" nesta fazenda.')
            return render(request, 'editar_safra.html', {
                'safra': safra, 
                'status_choices': Safra.STATUS_CHOICES
            })
        
        # Atualizar dados
        safra.nome = nome
        safra.data_inicio = data_inicio
        safra.data_fim = data_fim
        safra.status = status
        safra.adubacao = adubacao
        
        # Peso total (opcional)
        if peso_total_colhido:
            try:
                safra.peso_total_colhido = float(peso_total_colhido)
            except ValueError:
                messages.warning(request, 'Peso total inválido. Campo ignorado.')
        
        safra.save()
        
        messages.success(request, 'Safra atualizada com sucesso!')
        return redirect('detalhes_safra', safra_id=safra.id)
    
    context = {
        'safra': safra,
        'fazenda': safra.fazenda,
        'status_choices': Safra.STATUS_CHOICES,
    }
    
    return render(request, 'editar_safra.html', context)


@login_required(login_url='entrar')
def excluir_safra(request, safra_id):
    """
    Excluir uma safra (com confirmação)
    """
    try:
        safra = Safra.objects.get(id=safra_id, fazenda__produtor__usuario=request.user)
    except Safra.DoesNotExist:
        messages.error(request, 'Safra não encontrada.')
        return redirect('index')
    
    fazenda_id = safra.fazenda.id
    nome_safra = safra.nome
    
    # Verificar se há dados importantes
    if safra.talhoes.exists():
        messages.warning(request, 
            f'A safra "{nome_safra}" possui {safra.total_talhoes()} talhão(ões). '
            'Todos os dados serão perdidos!'
        )
    
    safra.delete()
    messages.success(request, f'Safra "{nome_safra}" excluída com sucesso.')
    
    return redirect('listar_safras_fazenda', fazenda_id=fazenda_id)


# ====== VIEWS PARA TALHÕES (BÁSICAS) ======

@login_required(login_url='entrar')
def criar_talhao(request, safra_id):
    """
    Criar novo talhão em uma safra
    """
    try:
        safra = Safra.objects.get(id=safra_id, fazenda__produtor__usuario=request.user)
    except Safra.DoesNotExist:
        messages.error(request, 'Safra não encontrada.')
        return redirect('index')
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        area_hectares = request.POST.get('area_hectares')
        data_plantio = request.POST.get('data_plantio')
        variedade_plantada = request.POST.get('variedade_plantada')
        populacao = request.POST.get('populacao')
        anotacoes = request.POST.get('anotacoes', '')
        
        # Validações básicas
        if not all([nome, area_hectares, data_plantio, variedade_plantada, populacao]):
            messages.error(request, 'Todos os campos obrigatórios devem ser preenchidos.')
            return render(request, 'criar_talhao.html', {'safra': safra})
        
        # Verificar nome único na safra
        if Talhao.objects.filter(safra=safra, nome=nome).exists():
            messages.error(request, f'Já existe um talhão "{nome}" nesta safra.')
            return render(request, 'criar_talhao.html', {'safra': safra})
        
        # Criar talhão
        talhao = Talhao.objects.create(
            safra=safra,
            nome=nome,
            area_hectares=area_hectares,
            data_plantio=data_plantio,
            variedade_plantada=variedade_plantada,
            populacao=populacao,
            anotacoes=anotacoes
        )
        
        messages.success(request, f'Talhão "{nome}" criado com sucesso!')
        return redirect('detalhes_safra', safra_id=safra.id)
    
    context = {
        'safra': safra,
        'fazenda': safra.fazenda,
    }
    
    return render(request, 'criar_talhao.html', context)


# ====== VIEWS PARA VARIEDADES (BÁSICAS) ======

@login_required(login_url='entrar')
def criar_variedade(request, safra_id):
    """
    Criar nova variedade em uma safra
    """
    try:
        safra = Safra.objects.get(id=safra_id, fazenda__produtor__usuario=request.user)
    except Safra.DoesNotExist:
        messages.error(request, 'Safra não encontrada.')
        return redirect('index')
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        cultura_base = request.POST.get('cultura_base')
        area_total_plantada = request.POST.get('area_total_plantada')
        
        # Validações
        if not all([nome, cultura_base, area_total_plantada]):
            messages.error(request, 'Todos os campos são obrigatórios.')
            return render(request, 'criar_variedade.html', {
                'safra': safra,
                'cultura_choices': Variedade.CULTURA_CHOICES
            })
        
        # Verificar nome único na safra
        if Variedade.objects.filter(safra=safra, nome=nome).exists():
            messages.error(request, f'Já existe uma variedade "{nome}" nesta safra.')
            return render(request, 'criar_variedade.html', {
                'safra': safra,
                'cultura_choices': Variedade.CULTURA_CHOICES
            })
        
        # Criar variedade
        variedade = Variedade.objects.create(
            safra=safra,
            nome=nome,
            cultura_base=cultura_base,
            area_total_plantada=area_total_plantada
        )
        
        messages.success(request, f'Variedade "{nome}" criada com sucesso!')
        return redirect('detalhes_safra', safra_id=safra.id)
    
    context = {
        'safra': safra,
        'fazenda': safra.fazenda,
        'cultura_choices': Variedade.CULTURA_CHOICES,
    }
    
    return render(request, 'criar_variedade.html', context)

@login_required(login_url='entrar')
def editar_talhao(request, talhao_id):
    """
    Editar dados de um talhão específico
    """
    try:
        talhao = Talhao.objects.get(id=talhao_id, safra__fazenda__produtor__usuario=request.user)
    except Talhao.DoesNotExist:
        messages.error(request, 'Talhão não encontrado.')
        return redirect('index')
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        area_hectares = request.POST.get('area_hectares')
        data_plantio = request.POST.get('data_plantio')
        data_colheita = request.POST.get('data_colheita')
        variedade_plantada = request.POST.get('variedade_plantada')
        populacao = request.POST.get('populacao')
        peso_colhido = request.POST.get('peso_colhido')
        anotacoes = request.POST.get('anotacoes', '')
        data_ultima_visita = request.POST.get('data_ultima_visita')
        data_proxima_visita = request.POST.get('data_proxima_visita')
        historico_visitas = request.POST.get('historico_visitas', '')
        
        # Validações básicas
        if not all([nome, area_hectares, data_plantio, variedade_plantada, populacao]):
            messages.error(request, 'Todos os campos obrigatórios devem ser preenchidos.')
            return render(request, 'editar_talhao.html', {'talhao': talhao})
        
        # Verificar nome único na safra (exceto o próprio talhão)
        if Talhao.objects.filter(
            safra=talhao.safra, 
            nome=nome
        ).exclude(id=talhao.id).exists():
            messages.error(request, f'Já existe outro talhão "{nome}" nesta safra.')
            return render(request, 'editar_talhao.html', {'talhao': talhao})
        
        # Validar área não pode ser negativa
        try:
            area_float = float(area_hectares)
            if area_float <= 0:
                messages.error(request, 'A área deve ser maior que zero.')
                return render(request, 'editar_talhao.html', {'talhao': talhao})
        except ValueError:
            messages.error(request, 'Área inválida.')
            return render(request, 'editar_talhao.html', {'talhao': talhao})
        
        # Validar população
        try:
            populacao_int = int(populacao)
            if populacao_int <= 0:
                messages.error(request, 'A população deve ser maior que zero.')
                return render(request, 'editar_talhao.html', {'talhao': talhao})
        except ValueError:
            messages.error(request, 'População inválida.')
            return render(request, 'editar_talhao.html', {'talhao': talhao})
        
        # Atualizar dados do talhão
        talhao.nome = nome
        talhao.area_hectares = area_hectares
        talhao.data_plantio = data_plantio
        talhao.variedade_plantada = variedade_plantada
        talhao.populacao = populacao
        talhao.anotacoes = anotacoes
        talhao.historico_visitas = historico_visitas
        
        # Campos opcionais
        if data_colheita:
            talhao.data_colheita = data_colheita
        else:
            talhao.data_colheita = None
            
        if peso_colhido:
            try:
                talhao.peso_colhido = float(peso_colhido)
            except ValueError:
                messages.warning(request, 'Peso colhido inválido. Campo ignorado.')
        else:
            talhao.peso_colhido = None
            
        if data_ultima_visita:
            talhao.data_ultima_visita = data_ultima_visita
        else:
            talhao.data_ultima_visita = None
            
        if data_proxima_visita:
            talhao.data_proxima_visita = data_proxima_visita
        else:
            talhao.data_proxima_visita = None
        
        # Salvar alterações
        talhao.save()
        
        messages.success(request, f'Talhão "{nome}" atualizado com sucesso!')
        return redirect('detalhes_safra', safra_id=talhao.safra.id)
    
    context = {
        'talhao': talhao,
        'safra': talhao.safra,
        'fazenda': talhao.safra.fazenda,
    }
    
    return render(request, 'editar_talhao.html', context)

@login_required(login_url='entrar')
def excluir_talhao(request, talhao_id):
    """
    Excluir um talhão específico (com confirmação)
    """
    try:
        talhao = Talhao.objects.get(id=talhao_id, safra__fazenda__produtor__usuario=request.user)
    except Talhao.DoesNotExist:
        messages.error(request, 'Talhão não encontrado.')
        return redirect('index')
    
    # Guardar informações antes de excluir
    safra_id = talhao.safra.id
    nome_talhao = talhao.nome
    area_talhao = talhao.area_hectares
    
    # Verificar se há dados importantes que serão perdidos
    dados_importantes = []
    
    if talhao.peso_colhido:
        dados_importantes.append(f'Peso colhido: {talhao.peso_colhido} kg')
    
    if talhao.data_colheita:
        dados_importantes.append(f'Data de colheita: {talhao.data_colheita.strftime("%d/%m/%Y")}')
    
    if talhao.fotos.exists():
        total_fotos = talhao.fotos.count()
        dados_importantes.append(f'{total_fotos} foto(s) anexada(s)')
    
    if talhao.historico_visitas:
        dados_importantes.append('Histórico de visitas')
    
    if talhao.anotacoes:
        dados_importantes.append('Anotações específicas')
    
    # Se há dados importantes, adicionar aviso
    if dados_importantes:
        aviso_dados = 'ATENÇÃO: Este talhão contém dados importantes que serão perdidos: ' + ', '.join(dados_importantes)
        messages.warning(request, aviso_dados)
    
    # Excluir o talhão
    try:
        talhao.delete()
        
        # Mensagem de sucesso
        messages.success(request, 
            f'Talhão "{nome_talhao}" ({area_talhao} ha) excluído com sucesso.'
        )
        
        # Log da exclusão (opcional - para auditoria)
        import logging
        logger = logging.getLogger(__name__)
        logger.info(
            f'Talhão excluído - ID: {talhao_id}, Nome: {nome_talhao}, '
            f'Área: {area_talhao} ha, Usuário: {request.user.username}'
        )
        
    except Exception as e:
        messages.error(request, f'Erro ao excluir talhão: {str(e)}')
        return redirect('editar_talhao', talhao_id=talhao_id)
    
    # Redirecionar para detalhes da safra
    return redirect('detalhes_safra', safra_id=safra_id)

@login_required(login_url='entrar')
def detalhes_talhao(request, talhao_id):
    """
    Exibe detalhes completos de um talhão específico
    """
    try:
        talhao = Talhao.objects.get(id=talhao_id, safra__fazenda__produtor__usuario=request.user)
    except Talhao.DoesNotExist:
        messages.error(request, 'Talhão não encontrado.')
        return redirect('index')
    
    # Buscar fotos do talhão (se existirem)
    fotos = []
    if hasattr(talhao, 'fotos'):
        fotos = talhao.fotos.all().order_by('-data_foto')
    
    # Calcular estatísticas do talhão
    stats = {
        'area_hectares': talhao.area_hectares,
        'populacao': talhao.populacao,
        'produtividade': talhao.produtividade(),
        'peso_colhido': talhao.peso_colhido,
        'status_colheita': talhao.status_colheita(),
        'dias_para_colheita': talhao.dias_para_colheita(),
        'total_fotos': len(fotos),
    }
    
    # Calcular população total plantada
    if talhao.area_hectares and talhao.populacao:
        stats['populacao_total'] = int(talhao.area_hectares * talhao.populacao)
    else:
        stats['populacao_total'] = 0
    
    # Calcular rendimento por planta (se colhido)
    if talhao.peso_colhido and stats['populacao_total'] > 0:
        stats['rendimento_por_planta'] = round((talhao.peso_colhido * 1000) / stats['populacao_total'], 2)  # em gramas
    else:
        stats['rendimento_por_planta'] = 0
    
    # Informações de datas
    datas_info = {
        'data_plantio': talhao.data_plantio,
        'data_colheita': talhao.data_colheita,
        'data_ultima_visita': talhao.data_ultima_visita,
        'data_proxima_visita': talhao.data_proxima_visita,
    }
    
    # Calcular dias desde plantio
    if talhao.data_plantio:
        from datetime import date
        dias_plantio = (date.today() - talhao.data_plantio).days
        datas_info['dias_desde_plantio'] = dias_plantio
        
        # Estimar fase da cultura baseado nos dias
        if dias_plantio <= 15:
            datas_info['fase_cultura'] = 'Germinação'
        elif dias_plantio <= 45:
            datas_info['fase_cultura'] = 'Desenvolvimento Inicial'
        elif dias_plantio <= 75:
            datas_info['fase_cultura'] = 'Crescimento Vegetativo'
        elif dias_plantio <= 105:
            datas_info['fase_cultura'] = 'Floração'
        elif dias_plantio <= 135:
            datas_info['fase_cultura'] = 'Formação de Grãos'
        else:
            datas_info['fase_cultura'] = 'Maturação'
    else:
        datas_info['dias_desde_plantio'] = 0
        datas_info['fase_cultura'] = 'Não definida'
    
    # Calcular próximas ações necessárias
    proximas_acoes = []
    
    if talhao.data_proxima_visita:
        from datetime import date
        dias_visita = (talhao.data_proxima_visita - date.today()).days
        if dias_visita <= 0:
            proximas_acoes.append({
                'tipo': 'visita_vencida',
                'titulo': 'Visita Vencida',
                'descricao': f'Visita agendada para {talhao.data_proxima_visita.strftime("%d/%m/%Y")}',
                'urgencia': 'alta'
            })
        elif dias_visita <= 7:
            proximas_acoes.append({
                'tipo': 'visita_proxima',
                'titulo': 'Visita Próxima',
                'descricao': f'Visita agendada em {dias_visita} dias',
                'urgencia': 'media'
            })
    
    if talhao.data_colheita and not talhao.peso_colhido:
        from datetime import date
        dias_colheita = (talhao.data_colheita - date.today()).days
        if dias_colheita <= 0:
            proximas_acoes.append({
                'tipo': 'colheita_vencida',
                'titulo': 'Colheita Atrasada',
                'descricao': f'Colheita prevista para {talhao.data_colheita.strftime("%d/%m/%Y")}',
                'urgencia': 'alta'
            })
        elif dias_colheita <= 15:
            proximas_acoes.append({
                'tipo': 'colheita_proxima',
                'titulo': 'Colheita Próxima',
                'descricao': f'Colheita prevista em {dias_colheita} dias',
                'urgencia': 'media'
            })
    
    # Verificar se precisa agendar próxima visita
    if not talhao.data_proxima_visita:
        proximas_acoes.append({
            'tipo': 'agendar_visita',
            'titulo': 'Agendar Visita',
            'descricao': 'Nenhuma visita agendada para este talhão',
            'urgencia': 'baixa'
        })
    
    # Informações da variedade (buscar em outras fontes se disponível)
    variedade_info = {
        'nome': talhao.variedade_plantada,
        'cultura_base': extrair_cultura_base(talhao.variedade_plantada),
    }
    
    # Comparar com outros talhões da mesma safra
    talhoes_safra = talhao.safra.talhoes.exclude(id=talhao.id)
    comparacao = {
        'total_talhoes_safra': talhoes_safra.count(),
        'area_media_safra': 0,
        'produtividade_media_safra': 0,
        'posicao_area': 0,
        'posicao_produtividade': 0,
    }
    
    if talhoes_safra.exists():
        # Área média
        areas = [t.area_hectares for t in talhoes_safra if t.area_hectares]
        if areas:
            comparacao['area_media_safra'] = round(sum(areas) / len(areas), 2)
            areas_ordenadas = sorted(areas + [talhao.area_hectares], reverse=True)
            comparacao['posicao_area'] = areas_ordenadas.index(talhao.area_hectares) + 1
        
        # Produtividade média
        produtividades = [t.produtividade() for t in talhoes_safra if t.produtividade() > 0]
        if produtividades and talhao.produtividade() > 0:
            comparacao['produtividade_media_safra'] = round(sum(produtividades) / len(produtividades), 2)
            prod_ordenadas = sorted(produtividades + [talhao.produtividade()], reverse=True)
            comparacao['posicao_produtividade'] = prod_ordenadas.index(talhao.produtividade()) + 1
    
    context = {
        'talhao': talhao,
        'safra': talhao.safra,
        'fazenda': talhao.safra.fazenda,
        'fotos': fotos,
        'stats': stats,
        'datas_info': datas_info,
        'proximas_acoes': proximas_acoes,
        'variedade_info': variedade_info,
        'comparacao': comparacao,
    }
    
    return render(request, 'detalhes_talhao.html', context)


def extrair_cultura_base(variedade_nome):
    """
    Extrai a cultura base do nome da variedade
    """
    if not variedade_nome:
        return 'Não definida'
    
    variedade_lower = variedade_nome.lower()
    
    culturas = {
        'milho': 'Milho',
        'soja': 'Soja', 
        'algodão': 'Algodão',
        'feijão': 'Feijão',
        'café': 'Café',
        'cana': 'Cana-de-açúcar',
        'arroz': 'Arroz',
        'trigo': 'Trigo',
    }
    
    for key, value in culturas.items():
        if key in variedade_lower:
            return value
    
    return 'Outras'

@login_required(login_url='entrar')
def criar_variedade(request, safra_id):
    """
    Criar nova variedade em uma safra
    """
    try:
        safra = Safra.objects.get(id=safra_id, fazenda__produtor__usuario=request.user)
    except Safra.DoesNotExist:
        messages.error(request, 'Safra não encontrada.')
        return redirect('index')
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        cultura_base = request.POST.get('cultura_base')
        area_total_plantada = request.POST.get('area_total_plantada')
        volume_total_colhido = request.POST.get('volume_total_colhido')
        
        # Validações básicas
        if not all([nome, cultura_base, area_total_plantada]):
            messages.error(request, 'Nome, cultura base e área plantada são obrigatórios.')
            return render(request, 'criar_variedade.html', {
                'safra': safra,
                'cultura_choices': Variedade.CULTURA_CHOICES
            })
        
        # Verificar nome único na safra
        if Variedade.objects.filter(safra=safra, nome=nome).exists():
            messages.error(request, f'Já existe uma variedade "{nome}" nesta safra.')
            return render(request, 'criar_variedade.html', {
                'safra': safra,
                'cultura_choices': Variedade.CULTURA_CHOICES
            })
        
        # Validar área
        try:
            area_float = float(area_total_plantada)
            if area_float <= 0:
                messages.error(request, 'A área plantada deve ser maior que zero.')
                return render(request, 'criar_variedade.html', {
                    'safra': safra,
                    'cultura_choices': Variedade.CULTURA_CHOICES
                })
        except ValueError:
            messages.error(request, 'Área plantada inválida.')
            return render(request, 'criar_variedade.html', {
                'safra': safra,
                'cultura_choices': Variedade.CULTURA_CHOICES
            })
        
        # Criar variedade
        variedade = Variedade.objects.create(
            safra=safra,
            nome=nome,
            cultura_base=cultura_base,
            area_total_plantada=area_total_plantada
        )
        
        # Volume colhido (opcional)
        if volume_total_colhido:
            try:
                variedade.volume_total_colhido = float(volume_total_colhido)
                variedade.save()
            except ValueError:
                messages.warning(request, 'Volume colhido inválido. Campo ignorado.')
        
        messages.success(request, f'Variedade "{nome}" criada com sucesso!')
        return redirect('detalhes_safra', safra_id=safra.id)
    
    context = {
        'safra': safra,
        'fazenda': safra.fazenda,
        'cultura_choices': Variedade.CULTURA_CHOICES,
    }
    
    return render(request, 'criar_variedade.html', context)

@login_required(login_url='entrar')
def excluir_variedade(request, variedade_id):
    """
    Excluir uma variedade específica (com confirmação)
    """
    try:
        variedade = Variedade.objects.get(id=variedade_id, safra__fazenda__produtor__usuario=request.user)
    except Variedade.DoesNotExist:
        messages.error(request, 'Variedade não encontrada.')
        return redirect('index')
    
    # Guardar informações antes de excluir
    safra_id = variedade.safra.id
    nome_variedade = variedade.nome
    cultura_base = variedade.get_cultura_base_display()
    area_plantada = variedade.area_total_plantada
    
    # Verificar se há dados importantes que serão perdidos
    dados_importantes = []
    
    if variedade.volume_total_colhido:
        dados_importantes.append(f'Volume colhido: {variedade.volume_total_colhido} kg')
    
    if variedade.area_total_plantada:
        dados_importantes.append(f'Área plantada: {area_plantada} hectares')
    
    # Verificar se há talhões usando esta variedade
    talhoes_relacionados = variedade.talhoes_desta_variedade()
    if talhoes_relacionados.exists():
        total_talhoes = talhoes_relacionados.count()
        dados_importantes.append(f'{total_talhoes} talhão(ões) usando esta variedade')
    
    # Se há dados importantes, adicionar aviso
    if dados_importantes:
        aviso_dados = 'ATENÇÃO: Esta variedade contém dados importantes que serão perdidos: ' + ', '.join(dados_importantes)
        messages.warning(request, aviso_dados)
    
    # Excluir a variedade
    try:
        variedade.delete()
        
        # Mensagem de sucesso
        messages.success(request, 
            f'Variedade "{nome_variedade}" ({cultura_base}) excluída com sucesso.'
        )
        
        # Log da exclusão (opcional - para auditoria)
        import logging
        logger = logging.getLogger(__name__)
        logger.info(
            f'Variedade excluída - ID: {variedade_id}, Nome: {nome_variedade}, '
            f'Cultura: {cultura_base}, Área: {area_plantada} ha, Usuário: {request.user.username}'
        )
        
    except Exception as e:
        messages.error(request, f'Erro ao excluir variedade: {str(e)}')
        return redirect('detalhes_safra', safra_id=safra_id)
    
    # Redirecionar para detalhes da safra
    return redirect('detalhes_safra', safra_id=safra_id)