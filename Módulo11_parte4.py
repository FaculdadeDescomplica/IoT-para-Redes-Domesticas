import json
import time
import random

class DispositivoIoTInseguro:
    def __init__(self, device_id, nome_proprietario):
        self.device_id = device_id
        self.nome_proprietario = nome_proprietario
        self.localizacao_atual = (0.0, 0.0) # Latitude, Longitude
        self.status_dispositivo = "online"

    def _gerar_localizacao_aleatoria(self):
        """Simula uma mudança de localização para o dispositivo."""
        self.localizacao_atual = (
            round(random.uniform(-90.0, 90.0), 4),  # Latitude
            round(random.uniform(-180.0, 180.0), 4) # Longitude
        )

    def coletar_dados_pessoais(self):
        """Coleta dados sensíveis que seriam enviados pelo dispositivo."""
        self._gerar_localizacao_aleatoria()
        dados = {
            "device_id": self.device_id,
            "proprietario": self.nome_proprietario, # Informação pessoal sensível
            "localizacao": {
                "latitude": self.localizacao_atual[0],
                "longitude": self.localizacao_atual[1]
            },
            "timestamp": time.time(),
            "status": self.status_dispositivo
        }
        return json.dumps(dados) # Retorna os dados como uma string JSON

    def enviar_dados_para_rede(self, dados_json_str):
        """
        Simula o envio de dados para a rede SEM criptografia.
        Na prática, isso seria uma comunicação HTTP sem HTTPS, ou MQTT sem TLS.
        """
        print(f"[{self.device_id}] Enviando dados (inseguro): {dados_json_str}")
        return dados_json_str # Retorna a string como se estivesse na rede, sem proteção

class ObservadorMalicioso:
    def __init__(self, nome="Intruso"):
        self.nome = nome
        self.dados_capturados = []

    def capturar_trafego(self, dados_em_rede_str):
        """
        Simula a captura de tráfego de rede pelo observador.
        Como o tráfego não é criptografado, ele pode ler os dados diretamente.
        """
        print(f"[{self.nome}] 🕵️‍♀️ Capturando dados na rede...")
        try:
            dados_lidos = json.loads(dados_em_rede_str)
            self.dados_capturados.append(dados_lidos)
            print(f"[{self.nome}] Dados decodificados: {json.dumps(dados_lidos, indent=2)}")
            print("-" * 30)
        except json.JSONDecodeError:
            print(f"[{self.nome}] Erro ao decodificar dados: Não é um JSON válido.")

    def mostrar_todos_dados_capturados(self):
        """Exibe todas as informações pessoais que foram capturadas pelo observador."""
        print(f"\n--- Relatório de Dados Pessoais Capturados por {self.nome} ---")
        if not self.dados_capturados:
            print("Nenhum dado capturado ainda.")
            return

        for i, dados in enumerate(self.dados_capturados):
            print(f"Captura {i+1}:")
            print(json.dumps(dados, indent=2))
            print("-" * 40)
        print("------------------------------------------")

# --- Execução da Simulação Principal ---
print("--- Iniciando Simulação de Exposição de Informações Pessoais ---")

# 1. Criação de um Dispositivo IoT Inseguro
sensor_rastreador = DispositivoIoTInseguro(
    device_id="rastreador_carro_XYZ789",
    nome_proprietario="João Silva" # Essa é a informação pessoal que será exposta
)

# 2. Criação de um Observador Malicioso (simulando um atacante)
intruso = ObservadorMalicioso("Atacante Externo")

print("\n--- Dispositivo IoT enviando dados sem proteção ---")
for i in range(2): # O dispositivo envia dados algumas vezes
    print(f"\nCiclo de Envio {i+1}:")
    dados_coletados = sensor_rastreador.coletar_dados_pessoais()
    # O dispositivo "envia" os dados para a rede
    dados_na_rede = sensor_rastreador.enviar_dados_para_rede(dados_coletados)

    # O observador "ouve" e captura os dados que estão na rede
    intruso.capturar_trafego(dados_na_rede)
    time.sleep(1) # Pequena pausa para simular o tempo

# 3. O atacante mostra os dados que conseguiu capturar
intruso.mostrar_todos_dados_capturados()

print("\n--- Simulação Concluída ---")
print("Como você pode ver, o 'Atacante Externo' conseguiu ler facilmente o nome")
print("do proprietário e a localização do dispositivo. Isso ocorre porque os dados")
print("foram transmitidos em **texto simples (sem criptografia)**, tornando-os vulneráveis à interceptação.")