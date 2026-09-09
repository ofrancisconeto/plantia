from django.contrib import admin
from .models import ChatConversa, ChatMensagem, ChatFeedback

# Register your models here.

# ADICIONAR no admin.py também:

@admin.register(ChatConversa)
class ChatConversaAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'titulo', 'data_criacao', 'total_mensagens', 'ativa']
    list_filter = ['ativa', 'data_criacao']
    search_fields = ['usuario__username', 'titulo']
    readonly_fields = ['data_criacao', 'data_ultima_mensagem']

@admin.register(ChatMensagem)
class ChatMensagemAdmin(admin.ModelAdmin):
    list_display = ['conversa', 'tipo', 'conteudo_resumido', 'timestamp', 'tokens_usados']
    list_filter = ['tipo', 'timestamp']
    search_fields = ['conteudo']
    readonly_fields = ['timestamp']
    
    def conteudo_resumido(self, obj):
        return obj.conteudo[:50] + "..." if len(obj.conteudo) > 50 else obj.conteudo
    conteudo_resumido.short_description = "Conteúdo"

@admin.register(ChatFeedback)
class ChatFeedbackAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'avaliacao', 'data_feedback']
    list_filter = ['avaliacao', 'data_feedback']
    readonly_fields = ['data_feedback']