import hashlib
import hmac
from cryptography.fernet import Fernet
import base64
import os
import datetime
import time

# --- Seção 1: Autenticação Segura ---
class DispositivoIoT:
    def __init__(self, id_dispositivo, chave_secreta):
        self.id_dispositivo = id_dispositivo
        self.chave_secreta = chave_secreta.encode('utf-8') # Codifica para bytes

    def gerar_token_autenticacao(self, desafio):
        """
        Gera um token de autenticação baseado em um desafio e na chave secreta.
        Isso simula um Hashed Message Authentication Code (HMAC).
        """
        desafio_bytes = desafio.encode('utf-8')
        # Usa HMAC para garantir que o token só pode ser gerado com a chave secreta
        token = hmac.new(self.chave_secreta, desafio_bytes, hashlib.sha256).hexdigest()
        return token

class ServidorIoT:
    def __init__(self, chaves_validas):
        self.chaves_validas = {id: chave.encode('utf-8') for id, chave in chaves_validas.items()}

    def verificar_autenticacao(self, id_dispositivo, desafio, token_recebido):
        """
        Verifica se o token recebido é válido para o dispositivo e desafio.
        """
        if id_dispositivo not in self.chaves_validas:
            print(f"❌ Dispositivo {id_dispositivo} não reconhecido.")
            return False

        chave_esperada = self.chaves_validas[id_dispositivo]
        desafio_bytes = desafio.encode('utf-8')
        # Recalcula o token que deveria ter sido gerado
        token_esperado = hmac.new(chave_esperada, desafio_bytes, hashlib.sha256).hexdigest()

        if hmac.compare_digest(token_esperado, token_recebido): # Comparação segura de HMACs
            print(f"✅ Autenticação bem-sucedida para o dispositivo {id_dispositivo}.")
            return True
        else:
            print(f"❌ Falha na autenticação para o dispositivo {id_dispositivo}.")
            return False

# --- Simulação de Autenticação Segura ---
print("--- Simulação de Autenticação Segura ---")
# Chaves secretas para dispositivos (na prática, seriam gerenciadas com muito mais segurança)
chaves_servidor = {
    "sensor_temperatura_01": "chave_super_secreta_sensor123",
    "atuador_luz_cozinha": "chave_muito_secreta_luz456"
}

servidor = ServidorIoT(chaves_servidor)

# Dispositivo 1 tentando autenticar
sensor_temp = DispositivoIoT("sensor_temperatura_01", "chave_super_secreta_sensor123")
desafio_atual = "minha_conexao_atual_123"
token_sensor = sensor_temp.gerar_token_autenticacao(desafio_atual) # CORRIGIDO AQUI
servidor.verificar_autenticacao("sensor_temperatura_01", desafio_atual, token_sensor)

# Dispositivo 2 (com chave errada) tentando autenticar
atuador_luz = DispositivoIoT("atuador_luz_cozinha", "chave_errada_para_luz")
token_atuador_errado = atuador_luz.gerar_token_autenticacao(desafio_atual) # CORRIGIDO AQUI
servidor.verificar_autenticacao("atuador_luz_cozinha", desafio_atual, token_atuador_errado)

# Dispositivo desconhecido tentando autenticar
token_desconhecido = DispositivoIoT("dispositivo_invasor", "qualquer_chave").gerar_token_autenticacao(desafio_atual)
servidor.verificar_autenticacao("dispositivo_invasor", desafio_atual, token_desconhecido)
print("\n")
# --- Seção 2: Criptografia de Dados ---
class CanalSeguroIoT:
    def __init__(self, chave_simetrica=None):
        if chave_simetrica is None:
            self.chave = Fernet.generate_key() # Gera uma nova chave
            print(f"✨ Chave de criptografia gerada (compartilhada): {self.chave.decode('utf-8')}")
        else:
            self.chave = chave_simetrica.encode('utf-8')
        self.fernet = Fernet(self.chave)

    def criptografar_mensagem(self, mensagem):
        """Criptografa a mensagem usando a chave Fernet."""
        mensagem_bytes = mensagem.encode('utf-8')
        mensagem_criptografada = self.fernet.encrypt(mensagem_bytes)
        return mensagem_criptografada

    def descriptografar_mensagem(self, mensagem_criptografada):
        """Descriptografa a mensagem usando a chave Fernet."""
        try:
            mensagem_descriptografada = self.fernet.decrypt(mensagem_criptografada).decode('utf-8')
            return mensagem_descriptografada
        except Exception as e:
            print(f"❌ Erro ao descriptografar: {e}")
            return None

# --- Simulação de Criptografia de Dados ---
print("--- Simulação de Criptografia de Dados ---")
# Gerar uma chave que seria compartilhada de forma segura entre os dispositivos
chave_compartilhada_str = Fernet.generate_key().decode('utf-8')

# Dispositivo IoT enviando dados
dispositivo_envia = CanalSeguroIoT(chave_compartilhada_str)
dados_sensíveis = "Temperatura atual: 25.7°C, Umidade: 60%"
mensagem_criptografada = dispositivo_envia.criptografar_mensagem(dados_sensíveis)
print(f"Mensagem original: '{dados_sensíveis}'")
print(f"Mensagem criptografada: {mensagem_criptografada.decode('utf-8')}")

# Servidor ou outro dispositivo IoT recebendo e descriptografando
dispositivo_recebe = CanalSeguroIoT(chave_compartilhada_str)
mensagem_descriptografada = dispositivo_recebe.descriptografar_mensagem(mensagem_criptografada)
print(f"Mensagem descriptografada: '{mensagem_descriptografada}'")

# Tentativa de descriptografia com chave errada
print("\n--- Tentativa de Descriptografia com Chave Errada ---")
chave_errada = Fernet.generate_key().decode('utf-8')
dispositivo_intruso = CanalSeguroIoT(chave_errada)
dispositivo_intruso.descriptografar_mensagem(mensagem_criptografada)
print("\n")

# --- Seção 3: Monitoramento de Atividade (Básico) ---
class MonitoramentoIoT:
    def __init__(self, limite_mensagens_por_minuto=5):
        self.limite_mensagens = limite_mensagens_por_minuto
        self.registros_atividade = {} # {id_dispositivo: [(timestamp, contagem_mensagens)]}

    def registrar_atividade(self, id_dispositivo, num_mensagens=1):
        """Registra a atividade de um dispositivo e verifica por anomalias."""
        agora = datetime.datetime.now()
        minuto_atual = agora.replace(second=0, microsecond=0)

        if id_dispositivo not in self.registros_atividade:
            self.registros_atividade[id_dispositivo] = []

        # Remove registros antigos (mais de 1 minuto)
        self.registros_atividade[id_dispositivo] = [
            (ts, count) for ts, count in self.registros_atividade[id_dispositivo]
            if (agora - ts).total_seconds() < 60
        ]

        # Atualiza ou adiciona o registro para o minuto atual
        encontrado = False
        for i, (ts, count) in enumerate(self.registros_atividade[id_dispositivo]):
            if ts == minuto_atual:
                self.registros_atividade[id_dispositivo][i] = (ts, count + num_mensagens)
                encontrado = True
                break
        if not encontrado:
            self.registros_atividade[id_dispositivo].append((minuto_atual, num_mensagens))

        # Calcula o total de mensagens no último minuto
        total_mensagens_ult_min = sum(count for ts, count in self.registros_atividade[id_dispositivo])

        if total_mensagens_ult_min > self.limite_mensagens:
            print(f"🚨 Alerta! Dispositivo {id_dispositivo} enviou {total_mensagens_ult_min} mensagens "
                  f"no último minuto, excedendo o limite de {self.limite_mensagens}.")
            return True
        else:
            print(f"🟢 Atividade normal para {id_dispositivo}. Mensagens no último minuto: {total_mensagens_ult_min}")
            return False

# --- Simulação de Monitoramento de Atividade ---
print("--- Simulação de Monitoramento de Atividade ---")
monitor = MonitoramentoIoT(limite_mensagens_por_minuto=3)

# Atividade normal
monitor.registrar_atividade("sensor_porta_01")
monitor.registrar_atividade("sensor_porta_01")
monitor.registrar_atividade("sensor_temperatura_02")
monitor.registrar_atividade("sensor_porta_01")

# Atividade anômala (simulando um ataque de negação de serviço ou dispositivo comprometido)
print("\n--- Simulando Ataque de Flood ---")
for _ in range(5): # Envia 5 mensagens rapidamente
    monitor.registrar_atividade("sensor_temperatura_02")

print("\n--- Atividade voltando ao normal ---")
# Simula passagem de tempo ou atividade reduzida
time.sleep(61) # Espera mais de um minuto para limpar os registros anteriores
monitor.registrar_atividade("sensor_temperatura_02")
print("\n")