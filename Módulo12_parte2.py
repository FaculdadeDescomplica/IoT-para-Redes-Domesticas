import hashlib
import secrets

class Dispositivo:
    def __init__(self, nome, tipo, mac_address):
        self.nome = nome
        self.tipo = tipo  # Ex: "Pessoal", "IoT"
        self.mac_address = mac_address
        self.conectado_a = None

    def __str__(self):
        return f"{self.nome} ({self.tipo}, MAC: {self.mac_address})"

class RedeWifi:
    def __init__(self, ssid, senha, banda, criptografia, eh_iot_rede=False):
        self.ssid = ssid
        self.senha_hash = hashlib.sha256(senha.encode()).hexdigest() # Armazena hash da senha
        self.banda = banda # "2.4 GHz" ou "5 GHz"
        self.criptografia = criptografia # Ex: "WPA2-PSK (AES)", "WPA3"
        self.dispositivos_conectados = []
        self.eh_iot_rede = eh_iot_rede # Indica se é uma rede dedicada para IoT

    def verificar_senha(self, senha_tentativa):
        return hashlib.sha256(senha_tentativa.encode()).hexdigest() == self.senha_hash

    def conectar_dispositivo(self, dispositivo):
        if self.eh_iot_rede and dispositivo.tipo != "IoT":
            print(f"🚫 Tentativa negada: {dispositivo.nome} ({dispositivo.tipo}) não pode se conectar à rede IoT dedicada '{self.ssid}'.")
            return False
        if not self.eh_iot_rede and dispositivo.tipo == "IoT":
            print(f"⚠️ Aviso: {dispositivo.nome} ({dispositivo.tipo}) se conectou à rede principal '{self.ssid}'. Idealmente, deveria estar na rede IoT.")

        print(f"  ✅ {dispositivo.nome} conectado a '{self.ssid}' ({self.banda}, {self.criptografia}).")
        self.dispositivos_conectados.append(dispositivo)
        dispositivo.conectado_a = self.ssid
        return True

    def desconectar_dispositivo(self, dispositivo):
        if dispositivo in self.dispositivos_conectados:
            self.dispositivos_conectados.remove(dispositivo)
            dispositivo.conectado_a = None
            print(f"  🔌 {dispositivo.nome} desconectado de '{self.ssid}'.")
            return True
        return False

    def __str__(self):
        return (f"Rede: '{self.ssid}' | Banda: {self.banda} | Segurança: {self.criptografia} | "
                f"IoT Dedicada: {self.eh_iot_rede}")

class RoteadorWifi:
    def __init__(self, nome="MeuRoteador"):
        self.nome = nome
        self.redes = {}
        print(f"Roteador '{self.nome}' inicializado.")

    def configurar_rede(self, ssid, senha, banda, criptografia, eh_iot_rede=False):
        if ssid in self.redes:
            print(f"❗ Rede '{ssid}' já existe. Ignorando configuração.")
            return
        nova_rede = RedeWifi(ssid, senha, banda, criptografia, eh_iot_rede)
        self.redes[ssid] = nova_rede
        print(f"✨ Rede '{ssid}' configurada com sucesso.")

    def tentar_conectar(self, dispositivo, ssid_alvo, senha_tentativa):
        print(f"\nDispositivo {dispositivo.nome} tentando conectar a '{ssid_alvo}'...")
        if ssid_alvo not in self.redes:
            print(f"❌ Rede '{ssid_alvo}' não encontrada.")
            return False

        rede = self.redes[ssid_alvo]
        if not rede.verificar_senha(senha_tentativa):
            print(f"❌ Senha incorreta para '{ssid_alvo}'.")
            return False

        return rede.conectar_dispositivo(dispositivo)

    def status(self):
        print(f"\n--- Status do Roteador '{self.nome}' ---")
        for ssid, rede in self.redes.items():
            print(f"{rede}")
            if rede.dispositivos_conectados:
                print("  Dispositivos Conectados:")
                for dev in rede.dispositivos_conectados:
                    print(f"    - {dev}")
            else:
                print("  Nenhum dispositivo conectado.")
        print("------------------------------------\n")

# --- Simulação da Configuração ---
print("Configurando o Roteador e Redes...")
meu_roteador = RoteadorWifi()

# 1. Configuração da Rede Principal (para dispositivos pessoais)
meu_roteador.configurar_rede(
    ssid="MinhaCasaSegura",
    senha="Senha_MUITO_Forte_e_Pessoal!@#$",
    banda="5 GHz",
    criptografia="WPA3"
)

# 2. Configuração da Rede IoT (segmentada e dedicada)
meu_roteador.configurar_rede(
    ssid="MinhaIoT_2.4G",
    senha="Senha_IoT_Mais_Curta_Mas_Unica#789", # Senha diferente!
    banda="2.4 GHz",
    criptografia="WPA2-PSK (AES)",
    eh_iot_rede=True # Marcamos como rede IoT dedicada
)

meu_roteador.status()

# --- Simulação de Conexão de Dispositivos ---
print("\n--- Tentativas de Conexão de Dispositivos ---")

# Dispositivos de Exemplo
celular = Dispositivo("Celular Pedro", "Pessoal", "AA:BB:CC:DD:EE:F1")
lampada_inteligente = Dispositivo("Lampada Sala", "IoT", "00:11:22:33:44:55")
camera_seguranca = Dispositivo("Camera Portao", "IoT", "CC:DD:EE:FF:11:22")
tablet = Dispositivo("Tablet Filha", "Pessoal", "F0:E0:D0:C0:B0:A0")

# Cenários de Conexão:

# Cenário 1: Conexão correta de dispositivo pessoal
meu_roteador.tentar_conectar(celular, "MinhaCasaSegura", "Senha_MUITO_Forte_e_Pessoal!@#$")

# Cenário 2: Conexão correta de dispositivo IoT na rede dedicada
meu_roteador.tentar_conectar(lampada_inteligente, "MinhaIoT_2.4G", "Senha_IoT_Mais_Curta_Mas_Unica#789")

# Cenário 3: Dispositivo IoT tentando conectar na rede principal (alerta/não recomendado)
meu_roteador.tentar_conectar(camera_seguranca, "MinhaCasaSegura", "Senha_MUITO_Forte_e_Pessoal!@#$")

# Cenário 4: Dispositivo pessoal tentando conectar na rede IoT (negado)
meu_roteador.tentar_conectar(tablet, "MinhaIoT_2.4G", "Senha_IoT_Mais_Curta_Mas_Unica#789")

# Cenário 5: Tentativa de conexão com senha incorreta
meu_roteador.tentar_conectar(celular, "MinhaCasaSegura", "senha_errada")

# Cenário 6: Tentativa de conexão com rede inexistente
meu_roteador.tentar_conectar(lampada_inteligente, "RedeInexistente", "qualquer_senha")

meu_roteador.status()

print("--- Simulação de Configuração de Rede Wi-Fi para IoT Concluída ---")
print("Esta simulação demonstra a importância da segmentação de rede, uso de senhas")
print("distintas e bandas de frequência apropriadas para dispositivos IoT.")