import paho.mqtt.client as mqtt
import time
import random
import threading

# --- Configurações do Broker MQTT ---
BROKER_ADDRESS = "broker.hivemq.com"  # Broker público para testes
PORT = 1883
TOPIC_PUBLISH = "simulador/dados/temperatura"
TOPIC_SUBSCRIBE = "simulador/controle/comando"  # Tópico para receber comandos
CLIENT_ID = f"python-mqtt-simulador-{random.randint(0, 1000)}"


# --- Funções de Callback MQTT ---

def on_connect(client, userdata, flags, rc):
    """Callback chamado quando o cliente se conecta ao broker."""
    if rc == 0:
        print(f"Conectado ao broker MQTT em {BROKER_ADDRESS} com sucesso! 👋")
        # Assina o tópico de controle após a conexão
        client.subscribe(TOPIC_SUBSCRIBE)
        print(f"Assinado ao tópico de recebimento: '{TOPIC_SUBSCRIBE}'")
    else:
        print(f"Falha na conexão, código de retorno: {rc} 😥")


def on_message(client, userdata, msg):
    """Callback chamado quando uma mensagem é recebida."""
    # Decodifica o payload da mensagem
    message_payload = msg.payload.decode()
    print(f"\n📢 MENSAGEM RECEBIDA no tópico '{msg.topic}': '{message_payload}'")

    # Exemplo de lógica baseada na mensagem recebida
    if "ligar" in message_payload.lower():
        print("💡 Comando 'ligar' recebido. Acendendo a luz virtual!")
    elif "desligar" in message_payload.lower():
        print("⚫ Comando 'desligar' recebido. Apagando a luz virtual!")
    else:
        print("🤷 Comando desconhecido.")


def on_publish(client, userdata, mid):
    """Callback chamado após a publicação de uma mensagem (opcional para feedback)."""
    # print(f"Publicação confirmada (mid={mid})")
    pass  # Para evitar muita saída no console


# --- Função de Publicação Contínua (executada em uma thread separada) ---

def publisher_loop(client, topic):
    """Loop para publicar mensagens continuamente."""
    print(f"Iniciando loop de publicação no tópico: '{topic}'")
    message_count = 0
    try:
        while True:
            # Simula um valor de temperatura
            temperature = round(random.uniform(20.0, 30.0), 2)
            message = f"Simulador: Temperatura={temperature}°C | Mensagem #{message_count + 1}"

            # Publica a mensagem
            result, mid = client.publish(topic, message)
            if result == mqtt.MQTT_ERR_SUCCESS:
                print(f"⬆️ Publicado: '{message}'")
            else:
                print(f"❌ Erro ao publicar: {result}")

            message_count += 1
            time.sleep(5)  # Publica a cada 5 segundos

    except KeyboardInterrupt:
        print("\nLoop de publicação encerrado.")
    except Exception as e:
        print(f"Erro no loop de publicação: {e}")


# --- Função Principal ---

def main():
    print("Iniciando simulador MQTT (Publisher e Subscriber)...")

    # 1. Cria a instância do cliente MQTT
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, CLIENT_ID)

    # 2. Atribui os callbacks
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_publish = on_publish

    # 3. Conecta ao broker
    try:
        client.connect(BROKER_ADDRESS, PORT, 60)
    except Exception as e:
        print(f"Não foi possível conectar ao broker: {e}")
        return

    # 4. Inicia o loop de rede do cliente MQTT em uma thread separada
    #    Isso permite que o cliente receba mensagens e gerencie a conexão
    client.loop_start()

    # 5. Inicia o loop de publicação em outra thread separada
    #    Assim, a publicação não bloqueia o recebimento de mensagens
    publisher_thread = threading.Thread(target=publisher_loop, args=(client, TOPIC_PUBLISH))
    publisher_thread.daemon = True  # Permite que a thread seja encerrada quando o programa principal termina
    publisher_thread.start()

    print("\nSimulador rodando! Pressione Ctrl+C para sair. ⏳")
    print(f"Envie mensagens para '{TOPIC_SUBSCRIBE}' de outro cliente para testar o recebimento.")

    try:
        # Mantém o programa principal vivo enquanto as threads trabalham
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nPrograma principal encerrado pelo usuário.")
    except Exception as e:
        print(f"Erro inesperado no loop principal: {e}")
    finally:
        print("Desconectando do broker MQTT... 👋")
        client.loop_stop()  # Para o loop de rede do cliente MQTT
        client.disconnect()  # Desconecta do broker
        print("Simulador encerrado.")


if __name__ == "__main__":
    main()