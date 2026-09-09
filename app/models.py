from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import openai
from django.conf import settings
import logging

# Create your models here.

class Produtor(models.Model):
    nome_produtor = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    telefone = models.CharField(max_length=15)
    cpf = models.CharField(max_length=11)
    cnpj = models.CharField(max_length=14)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, default=0)
    
    def __str__(self):
        return self.nome_produtor


class Fazenda(models.Model):
    nome_fazenda = models.CharField(max_length=100)
    hectares = models.IntegerField()
    hectares_plantados = models.IntegerField()
    status_safra = models.CharField(max_length=100)
    data_ultima_visita = models.DateField()
    data_proxima_visita = models.DateField()
    estado = models.CharField(max_length=100)
    cidade = models.CharField(max_length=100)
    coordenadas = models.CharField(max_length=2)
    cultura_principal = models.CharField(max_length=100, default=1)
    produtor = models.ForeignKey(Produtor, on_delete=models.CASCADE, default=0)
    
    def __str__(self):
        return self.nome_fazenda


class Safra(models.Model):
    """
    Safra - Período de plantio/colheita em uma fazenda
    """
    fazenda = models.ForeignKey(Fazenda, on_delete=models.CASCADE, related_name='safras')
    nome = models.CharField(max_length=100, help_text="Ex: Safra 24/25")
    data_inicio = models.DateField(help_text="Início do período da safra")
    data_fim = models.DateField(help_text="Fim do período da safra")
    
    # Status da safra
    STATUS_CHOICES = [
        ('planejamento', 'Planejamento'),
        ('plantio', 'Em Plantio'),
        ('desenvolvimento', 'Em Desenvolvimento'),
        ('colheita', 'Em Colheita'),
        ('finalizada', 'Finalizada'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planejamento')
    
    # Dados opcionais para relatório geral
    peso_total_colhido = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="Peso total em kg (quando colheita é misturada)"
    )
    
    # Adubação da safra
    adubacao = models.TextField(
        blank=True,
        help_text="Estratégia de adubação usada nesta safra"
    )
    
    # Metadados
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-data_inicio']
        verbose_name = "Safra"
        verbose_name_plural = "Safras"
        unique_together = ['fazenda', 'nome']  # Nome único por fazenda
    
    def __str__(self):
        return f"{self.nome} - {self.fazenda.nome_fazenda}"
    
    def area_total_plantada(self):
        """Soma das áreas de todos os talhões da safra"""
        return self.talhoes.aggregate(
            total=models.Sum('area_hectares')
        )['total'] or 0
    
    def peso_total_calculado(self):
        """Soma dos pesos de todos os talhões (se informados individualmente)"""
        return self.talhoes.aggregate(
            total=models.Sum('peso_colhido')
        )['total'] or 0
    
    def produtividade_media(self):
        """Produtividade média em sacas/hectare"""
        peso = self.peso_total_colhido or self.peso_total_calculado()
        area = self.area_total_plantada()
        
        if peso and area:
            return round((peso / area) / 60, 2)  # 60kg = 1 saca
        return 0
    
    def total_variedades(self):
        """Quantidade de variedades diferentes na safra"""
        return self.variedades.count()
    
    def total_talhoes(self):
        """Quantidade de talhões na safra"""
        return self.talhoes.count()
    
    def duracao_safra(self):
        """Duração da safra em dias"""
        if self.data_inicio and self.data_fim:
            return (self.data_fim - self.data_inicio).days
        return 0


class Talhao(models.Model):
    """
    Talhão - Divisão específica da terra dentro de uma safra
    """
    safra = models.ForeignKey(Safra, on_delete=models.CASCADE, related_name='talhoes')
    nome = models.CharField(max_length=100, help_text="Nome ou número do talhão")
    area_hectares = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Área do talhão em hectares"
    )
    
    # Datas específicas do talhão
    data_plantio = models.DateField(help_text="Data de plantio deste talhão")
    data_colheita = models.DateField(null=True, blank=True, help_text="Data de colheita deste talhão")
    
    # Variedade plantada no talhão
    variedade_plantada = models.CharField(
        max_length=100,
        help_text="Variedade plantada neste talhão (ex: Milho Olimpo)"
    )
    
    # Dados técnicos
    populacao = models.IntegerField(
        help_text="Quantidade de plantas por hectare",
        validators=[MinValueValidator(1)]
    )
    
    # Peso colhido específico do talhão
    peso_colhido = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Peso líquido colhido neste talhão (kg)"
    )
    
    # Visitas
    data_ultima_visita = models.DateField(null=True, blank=True)
    data_proxima_visita = models.DateField(null=True, blank=True)
    historico_visitas = models.TextField(
        blank=True,
        help_text="Anotações das visitas realizadas"
    )
    
    # Anotações gerais
    anotacoes = models.TextField(
        blank=True,
        help_text="Anotações específicas deste talhão"
    )
    
    # Metadados
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['nome']
        verbose_name = "Talhão"
        verbose_name_plural = "Talhões"
        unique_together = ['safra', 'nome']  # Nome único por safra
    
    def __str__(self):
        return f"{self.nome} - {self.safra.nome}"
    
    def produtividade(self):
        """Produtividade específica deste talhão em sacas/hectare"""
        if self.peso_colhido and self.area_hectares:
            return round((self.peso_colhido / self.area_hectares) / 60, 2)
        return 0
    
    def dias_para_colheita(self):
        """Dias restantes até a colheita (se ainda não colhida)"""
        if self.data_colheita and not self.peso_colhido:
            from datetime import date
            hoje = date.today()
            if self.data_colheita > hoje:
                return (self.data_colheita - hoje).days
        return None
    
    def status_colheita(self):
        """Status da colheita do talhão"""
        if self.peso_colhido:
            return 'Colhido'
        elif self.data_colheita:
            from datetime import date
            if self.data_colheita <= date.today():
                return 'Atrasado'
            else:
                return 'Programado'
        return 'Não programado'


class FotoTalhao(models.Model):
    """
    Fotos dos talhões
    """
    talhao = models.ForeignKey(Talhao, on_delete=models.CASCADE, related_name='fotos')
    imagem = models.ImageField(upload_to='talhoes_fotos/%Y/%m/')
    descricao = models.CharField(max_length=200, blank=True)
    data_foto = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-data_foto']
        verbose_name = "Foto do Talhão"
        verbose_name_plural = "Fotos dos Talhões"
    
    def __str__(self):
        return f"Foto {self.talhao.nome} - {self.data_foto.strftime('%d/%m/%Y')}"


class Variedade(models.Model):
    """
    Variedades de culturas usadas em uma safra
    """
    safra = models.ForeignKey(Safra, on_delete=models.CASCADE, related_name='variedades')
    nome = models.CharField(max_length=100, help_text="Nome da variedade (ex: Milho Olimpo)")
    
    # Cultura base
    CULTURA_CHOICES = [
        ('soja', 'Soja'),
        ('milho', 'Milho'),
        ('algodao', 'Algodão'),
        ('feijao', 'Feijão'),
        ('cafe', 'Café'),
        ('cana', 'Cana-de-açúcar'),
        ('arroz', 'Arroz'),
        ('trigo', 'Trigo'),
        ('outros', 'Outros'),
    ]
    cultura_base = models.CharField(max_length=20, choices=CULTURA_CHOICES)
    
    # Dados consolidados da variedade na safra
    area_total_plantada = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Área total plantada com esta variedade (hectares)"
    )
    
    volume_total_colhido = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Volume total colhido desta variedade (kg)"
    )
    
    # Metadados
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['cultura_base', 'nome']
        verbose_name = "Variedade"
        verbose_name_plural = "Variedades"
        unique_together = ['safra', 'nome']  # Nome único por safra
    
    def __str__(self):
        return f"{self.nome} ({self.get_cultura_base_display()})"
    
    def produtividade(self):
        """Produtividade desta variedade em sacas/hectare"""
        if self.volume_total_colhido and self.area_total_plantada:
            return round((self.volume_total_colhido / self.area_total_plantada) / 60, 2)
        return 0
    
    def talhoes_desta_variedade(self):
        """Retorna talhões que usam esta variedade"""
        return self.safra.talhoes.filter(variedade_plantada=self.nome)
    
    def total_talhoes(self):
        """Quantidade de talhões que usam esta variedade"""
        return self.talhoes_desta_variedade().count()


class ChatConversa(models.Model):
    """
    Conversa do usuário com Seu Eduardo
    """
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=100, default="Conversa com Seu Eduardo")
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_ultima_mensagem = models.DateTimeField(auto_now=True)
    ativa = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-data_ultima_mensagem']
        verbose_name = "Conversa do Chat"
        verbose_name_plural = "Conversas do Chat"
    
    def __str__(self):
        return f"Conversa de {self.usuario.username} - {self.data_criacao.strftime('%d/%m/%Y')}"
    
    def primeira_mensagem(self):
        """Retorna a primeira mensagem do usuário para usar como título"""
        primeira = self.mensagens.filter(tipo='usuario').first()
        if primeira:
            return primeira.conteudo[:50] + "..." if len(primeira.conteudo) > 50 else primeira.conteudo
        return "Nova conversa"
    
    def total_mensagens(self):
        """Conta total de mensagens na conversa"""
        return self.mensagens.count()


class ChatMensagem(models.Model):
    """
    Mensagem individual do chat
    """
    TIPO_CHOICES = [
        ('usuario', 'Usuário'),
        ('eduardo', 'Seu Eduardo'),
        ('sistema', 'Sistema'),
    ]
    
    conversa = models.ForeignKey(ChatConversa, on_delete=models.CASCADE, related_name='mensagens')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    conteudo = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    tokens_usados = models.IntegerField(default=0, null=True, blank=True)
    tempo_resposta = models.FloatField(default=0.0, null=True, blank=True)  # em segundos
    
    class Meta:
        ordering = ['timestamp']
        verbose_name = "Mensagem do Chat"
        verbose_name_plural = "Mensagens do Chat"
    
    def __str__(self):
        return f"{self.get_tipo_display()}: {self.conteudo[:30]}..."
    
    def formato_timestamp(self):
        """Retorna timestamp formatado para o chat"""
        return self.timestamp.strftime('%H:%M')


class ChatFeedback(models.Model):
    """
    Feedback do usuário sobre as respostas do Seu Eduardo
    """
    AVALIACAO_CHOICES = [
        ('like', '👍 Gostei'),
        ('dislike', '👎 Não gostei'),
    ]
    
    mensagem = models.OneToOneField(ChatMensagem, on_delete=models.CASCADE, related_name='feedback')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    avaliacao = models.CharField(max_length=10, choices=AVALIACAO_CHOICES)
    comentario = models.TextField(blank=True, null=True)
    data_feedback = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Feedback do Chat"
        verbose_name_plural = "Feedbacks do Chat"
    
    def __str__(self):
        return f"{self.get_avaliacao_display()} - {self.usuario.username}"
    
