"""
URL configuration for setup project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from app.views import (
    entrar, cadastrar, index, adicionar_produtor, adicionar_fazenda, 
    sair, editar_produtor, excluir_produtor, ver_detalhes, 
    ver_detalhes_fazenda, landing, gerar_relatorio_view, 
    preview_dados_fazenda, test_openai, get_weather,editar_fazenda,
    excluir_fazenda, gerar_relatorio_view, download_relatorio, customizar_relatorio, download_relatorio_pdf,
    chat_seu_eduardo, enviar_mensagem_eduardo, nova_conversa_eduardo,
    historico_conversas, feedback_mensagem, listar_safras_fazenda,
    criar_safra, detalhes_safra, editar_safra, excluir_safra,
    criar_talhao, criar_variedade, editar_talhao, excluir_talhao,
    detalhes_talhao, criar_variedade, excluir_variedade
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # URLs principais
    path('', landing, name='landing'),
    path('entrar/', entrar, name='entrar'),
    path('cadastrar/', cadastrar, name='cadastrar'),
    path('sair/', sair, name='sair'),
    path('index/', index, name='index'),
    
    # URLs de produtores
    path('adicionar-produtor/', adicionar_produtor, name='adicionar_produtor'),
    path('editar-produtor/<int:id>/', editar_produtor, name='editar_produtor'),
    path('excluir-produtor/<int:id>/', excluir_produtor, name='excluir_produtor'),
    path('ver-detalhes/<int:id>/', ver_detalhes, name='ver_detalhes'),
    
    # URLs de fazendas
    path('adicionar-fazenda/<int:id>/', adicionar_fazenda, name='adicionar_fazenda'),
    path('editar-fazenda/<int:id>/', editar_fazenda, name='editar_fazenda'),
    path('excluir-fazenda/<int:id>/', excluir_fazenda, name='excluir_fazenda'),
    path('ver-detalhes-fazenda/<int:id>/', ver_detalhes_fazenda, name='ver_detalhes_fazenda'),
    
    # URLs de relatórios IA 
    path('relatorio/customizar/<int:id>/', customizar_relatorio, name='customizar_relatorio'),
    path('relatorio/<int:id>/', gerar_relatorio_view, name='gerar_relatorio_view'),
    path('relatorio/download/<int:id>/', download_relatorio, name='download_relatorio'),
    path('relatorio/pdf/<int:id>/', download_relatorio_pdf, name='download_relatorio_pdf'),
    
 
    path('weather/<str:city>/', get_weather, name='get_weather'),
    path('test-openai/', test_openai, name='test_openai'),
    path('preview-dados/<int:id>/', preview_dados_fazenda, name='preview_dados_fazenda'),
    
    path('chat/', chat_seu_eduardo, name='chat_seu_eduardo'),
    path('chat/enviar/', enviar_mensagem_eduardo, name='enviar_mensagem_eduardo'),
    path('chat/nova/', nova_conversa_eduardo, name='nova_conversa_eduardo'),
    path('chat/historico/', historico_conversas, name='historico_conversas'),
    path('chat/feedback/', feedback_mensagem, name='feedback_mensagem'),
    path('fazenda/<int:fazenda_id>/safras/', listar_safras_fazenda, name='listar_safras_fazenda'),
    path('fazenda/<int:fazenda_id>/safras/criar/', criar_safra, name='criar_safra'),
    path('safra/<int:safra_id>/',detalhes_safra, name='detalhes_safra'),
    path('safra/<int:safra_id>/editar/', editar_safra, name='editar_safra'),
    path('safra/<int:safra_id>/excluir/', excluir_safra, name='excluir_safra'),
    path('safra/<int:safra_id>/talhoes/criar/', criar_talhao, name='criar_talhao'),
    path('safra/<int:safra_id>/variedades/criar/', criar_variedade, name='criar_variedade'),
    path('talhao/<int:talhao_id>/editar/', editar_talhao, name='editar_talhao'),
    path('talhao/<int:talhao_id>/excluir/', excluir_talhao, name='excluir_talhao'),
    path('talhao/<int:talhao_id>/', detalhes_talhao, name='detalhes_talhao'),
    path('safra/<int:safra_id>/variedades/criar/', criar_variedade, name='criar_variedade'),
    path('variedade/<int:variedade_id>/excluir/', excluir_variedade, name='excluir_variedade'),
]  