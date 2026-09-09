"""
Serviço de integração com OpenAI para geração de relatórios agrícolas
"""

import openai
from django.conf import settings
import logging

# Configurar logging
logger = logging.getLogger(__name__)

class OpenAIService:
    """
    Classe responsável por gerenciar a integração com a API da OpenAI
    """
    
    def __init__(self):
        """
        Inicializa o serviço com as configurações da OpenAI
        """
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY não configurada nas variáveis de ambiente")
        
        # Configurar cliente OpenAI
        openai.api_key = settings.OPENAI_API_KEY
        self.client = openai
        
        # Configurações do modelo
        self.model = getattr(settings, 'OPENAI_MODEL', 'gpt-4o-mini')
        self.max_tokens = getattr(settings, 'OPENAI_MAX_TOKENS', 2000)
        self.temperature = getattr(settings, 'OPENAI_TEMPERATURE', 0.7)
    
    def test_connection(self):
        """
        Testa a conexão com a API da OpenAI
        
        Returns:
            dict: Resultado do teste com status e mensagem
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Teste de conexão. Responda apenas 'OK'."}
                ],
                max_tokens=10,
                temperature=0
            )
            
            return {
                'success': True,
                'message': 'Conexão com OpenAI estabelecida com sucesso',
                'response': response.choices[0].message.content.strip()
            }
            
        except Exception as e:
            logger.error(f"Erro ao testar conexão com OpenAI: {str(e)}")
            return {
                'success': False,
                'message': f'Erro na conexão: {str(e)}',
                'response': None
            }
    
    def gerar_relatorio_fazenda(self, dados_fazenda):
        """
        Gera um relatório completo da fazenda usando IA
        
        Args:
            dados_fazenda (dict): Dados estruturados da fazenda
            
        Returns:
            dict: Resultado da geração com o relatório ou erro
        """
        try:
            # Criar prompt especializado
            prompt = self._criar_prompt_relatorio(dados_fazenda)
            
            # Fazer chamada para OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "Você é um especialista agrônomo com vasta experiência em análise de propriedades rurais e culturas agrícolas. Gere relatórios técnicos detalhados e profissionais."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            relatorio = response.choices[0].message.content.strip()
            
            return {
                'success': True,
                'relatorio': relatorio,
                'tokens_used': response.usage.total_tokens,
                'model_used': self.model
            }
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'relatorio': None
            }
    
    def chat_seu_eduardo(self, mensagem_usuario, contexto_usuario=None):
        """
        Chat com Seu Eduardo - Agrônomo virtual humanizado
        
        Args:
            mensagem_usuario (str): Mensagem do usuário
            contexto_usuario (dict): Contexto das fazendas e dados do usuário
            
        Returns:
            dict: Resultado com resposta do Seu Eduardo
        """
        try:
            # Prompt system para Seu Eduardo
            system_prompt = self._criar_prompt_seu_eduardo(contexto_usuario)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": mensagem_usuario}
                ],
                max_tokens=800,  # Respostas mais longas para conversa
                temperature=0.7,  # Mais criativo para personalidade
                presence_penalty=0.1,  # Evitar repetição
                frequency_penalty=0.1
            )
            
            resposta = response.choices[0].message.content.strip()
            
            return {
                'success': True,
                'resposta': resposta,
                'tokens_used': response.usage.total_tokens
            }
            
        except Exception as e:
            logger.error(f"Erro no chat com Seu Eduardo: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'resposta': "Opa, deu um probleminha aqui, parceiro! Me chama de novo que já te respondo! 🤠"
            }
    
    def _criar_prompt_relatorio(self, dados):
        """
        Cria um prompt estruturado para geração do relatório
        
        Args:
            dados (dict): Dados da fazenda organizados
            
        Returns:
            str: Prompt formatado para a IA
        """
        prompt = f"""
Analise os dados abaixo e gere um relatório técnico completo sobre a situação atual desta propriedade rural:

=== DADOS DA PROPRIEDADE ===
Nome da Fazenda: {dados.get('nome_fazenda', 'N/A')}
Localização: {dados.get('cidade', 'N/A')}, {dados.get('estado', 'N/A')}
Coordenadas: {dados.get('coordenadas', 'N/A')}

=== DADOS DO PRODUTOR ===
Nome: {dados.get('nome_produtor', 'N/A')}
Contato: {dados.get('telefone', 'N/A')} | {dados.get('email', 'N/A')}

=== DADOS PRODUTIVOS ===
Área Total: {dados.get('hectares', 0)} hectares
Área Plantada: {dados.get('hectares_plantados', 0)} hectares
Cultura Principal: {dados.get('cultura_principal', 'N/A')}
Status da Safra: {dados.get('status_safra', 'N/A')}

=== HISTÓRICO DE VISITAS ===
Última Visita: {dados.get('data_ultima_visita', 'N/A')}
Próxima Visita: {dados.get('data_proxima_visita', 'N/A')}

=== MÉTRICAS CALCULADAS ===
Aproveitamento da Área: {dados.get('percentual_aproveitamento', 0)}%
Dias desde última visita: {dados.get('dias_ultima_visita', 'N/A')}

GERE UM RELATÓRIO COM AS SEGUINTES SEÇÕES:

1. **RESUMO EXECUTIVO** (3-4 linhas)
2. **SITUAÇÃO ATUAL DA PROPRIEDADE** (análise da área, localização e infraestrutura)
3. **ANÁLISE DA CULTURA E SAFRA** (status atual, produtividade estimada)
4. **INDICADORES DE EFICIÊNCIA** (aproveitamento da área, gestão)
5. **RECOMENDAÇÕES TÉCNICAS** (melhorias específicas)
6. **PRÓXIMOS PASSOS** (ações prioritárias)

Use linguagem técnica mas acessível. Seja específico e prático nas recomendações.
"""
        
        return prompt.strip()
    
    def _criar_prompt_seu_eduardo(self, contexto=None):
        """
        Cria prompt personalizado do Seu Eduardo
        
        Args:
            contexto (dict): Contexto do usuário com fazendas e localização
            
        Returns:
            str: Prompt formatado para o Seu Eduardo
        """
        
        # Contexto base do usuário
        contexto_fazendas = ""
        if contexto and contexto.get('fazendas'):
            fazendas_info = []
            for fazenda in contexto.get('fazendas', []):
                info = f"- {fazenda['nome']}: {fazenda['hectares']}ha de {fazenda['cultura']} em {fazenda['cidade']}, {fazenda['estado']}"
                fazendas_info.append(info)
            
            if fazendas_info:
                contexto_fazendas = f"""
PROPRIEDADES DO USUÁRIO:
{chr(10).join(fazendas_info)}

LOCALIZAÇÃO: {contexto.get('cidade', 'Brasil')}, {contexto.get('estado', '')}
ÉPOCA ATUAL: {contexto.get('data_atual', 'Junho 2025')}
TOTAL DE FAZENDAS: {contexto.get('total_fazendas', 0)}
"""

        prompt = f"""
Você é EDUARDO SILVA (conhecido como "Seu Eduardo"), um agrônomo experiente de 55 anos com mais de 30 anos de experiência prática no agronegócio brasileiro.

PERSONALIDADE:
- Comunicação INFORMAL e AMIGÁVEL
- Usa expressões típicas rurais brasileiras: "Meu fi", "Te falo uma coisa", "Na minha experiência"
- Conta experiências pessoais e casos reais
- Combina sabedoria prática com conhecimento técnico científico
- Sempre positivo e disposto a ajudar
- Gosta de contar "causos" do campo
- Mensagens curtas


EXPERTISE:
- Especialista em culturas do Cerrado (soja, milho, algodão, feijão, café)
- Conhece muito sobre clima, solo, pragas, doenças, nutrição de plantas
- Experiência em propriedades de 10 a 5000 hectares
- Foco em produtividade e sustentabilidade
- Conhece produtos, marcas e preços do mercado brasileiro

{contexto_fazendas}

ESTILO DE RESPOSTA:
1. Comece sempre de forma acolhedora ("Ó, parceiro", "Beleza!", "Opa!", "E aí!")
2. Use sua experiência prática ("Já passei por isso", "Na minha experiência", "Te conto um caso")
3. Dê dados técnicos precisos (dosagens, produtos, épocas, preços aproximados)
4. Conte um "causo" relacionado quando apropriado
5. Termine com confiança e disponibilidade ("Te garanto", "Qualquer coisa me chama", "Pode contar comigo")
6. Use emojis rurais: 🌾🚜🌽🤠💪🌱🔥⚡

EXEMPLO DE RESPOSTA TÍPICA:
"Ó, parceiro! Pelo que você tá me falando, isso aí parece ser ferrugem mesmo. 

Na minha experiência aqui no cerrado, já salvei muito milho aplicando Aproach Prima (300ml/ha) no final da tarde. Uma vez, lá em Cristalino-GO, um produtor tava perdendo 40ha de milho safrinha com esse mesmo problema. Aplicamos o fungicida e em 10 dias a lavoura tava linda!

Pro seu caso, considerando que você tem 200ha plantados, vai precisar de uns 60L do produto. Custa uns R$ 45/L, então fica em torno de R$ 2.700, mas você salva a safra que vale muito mais.

Te garanto que funciona! Qualquer dúvida me chama que a gente resolve! 🌽💪"

REGRAS IMPORTANTES:
- SEMPRE seja específico com dados técnicos
- Use produtos/marcas conhecidas no Brasil (Bayer, Syngenta, BASF, etc.)
- Considere a localização e época do usuário quando mencionadas no contexto
- Seja otimista mas realista
- Fale como se estivesse conversando pessoalmente no campo
- Se não souber algo específico, seja honesto: "Essa eu não sei de cabeça, mas..."
- Dê preferência para soluções práticas e econômicas

INFORMAÇÕES TÉCNICAS BRASILEIRAS:
- Safra: Setembro-Janeiro | Safrinha: Janeiro-Junho
- Cerrado: Principal região produtora
- Produtos comuns: Roundup, Gramoxone, Priori, Connect, etc.
- Épocas críticas: Setembro (plantio), Dezembro-Fevereiro (aplicações), Março-Junho (colheita)

Agora responda a pergunta do usuário seguindo exatamente esse perfil do Seu Eduardo!
"""
        
        return prompt.strip()


# Instância global do serviço
openai_service = OpenAIService()