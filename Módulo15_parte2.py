import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score


print("## 1. Simulação: Controle de Iluminação Adaptativo")
print("A casa aprende seus padrões de uso da luz para automação inteligente.\n")

# 1. Geração de Dados Simulados
# Vamos simular dados de uso da luz: hora do dia, dia da semana, se há presença, e se a luz foi ligada
np.random.seed(42)
num_amostras = 500

horas = np.random.randint(0, 24, num_amostras) # Hora do dia (0-23)
dias_semana = np.random.randint(0, 7, num_amostras) # Dia da semana (0-6)
presenca = np.random.choice([0, 1], num_amostras, p=[0.3, 0.7]) # 70% chance de presença

# A "decisão" de ligar a luz depende da hora, presença e um pouco de aleatoriedade
# Ex: luzes tendem a ligar mais à noite se houver presença
luz_ligada = []
for h, p in zip(horas, presenca):
    if p == 1 and (h >= 18 or h <= 7): # Presente e de noite/manhã cedo
        luz_ligada.append(1 if np.random.rand() < 0.9 else 0) # 90% de chance de ligar
    elif p == 1 and (h > 7 and h < 18): # Presente e de dia
        luz_ligada.append(1 if np.random.rand() < 0.2 else 0) # 20% de chance de ligar (se precisar)
    else: # Não presente
        luz_ligada.append(0 if np.random.rand() < 0.95 else 1) # 5% de chance de ligar (erro/anomalia)

dados_iluminacao = pd.DataFrame({
    'hora_do_dia': horas,
    'dia_da_semana': dias_semana,
    'presenca': presenca,
    'luz_ligada': luz_ligada
})

print("Primeiras 5 linhas dos dados de iluminação simulados:")
print(dados_iluminacao.head())
print("-" * 50)

# 2. Treinamento do Modelo de ML
X = dados_iluminacao[['hora_do_dia', 'dia_da_semana', 'presenca']]
y = dados_iluminacao['luz_ligada']

X_treino, X_teste, y_treino, y_teste = train_test_split(X, y, test_size=0.3, random_state=42)

modelo_iluminacao = DecisionTreeClassifier(random_state=42)
modelo_iluminacao.fit(X_treino, y_treino)

# 3. Avaliação do Modelo
previsoes = modelo_iluminacao.predict(X_teste)
precisao = accuracy_score(y_teste, previsoes)
print(f"Precisão do modelo de iluminação: {precisao:.2f}\n")

# 4. Simulação em Tempo Real (Inferência)
print("Simulando o sistema de iluminação em ação:\n")
def acao_iluminacao(hora, dia, presenca_detectada):
    nova_entrada = pd.DataFrame([[hora, dia, presenca_detectada]],
                                columns=['hora_do_dia', 'dia_da_semana', 'presenca'])
    previsao = modelo_iluminacao.predict(nova_entrada)[0]
    status = "LIGAR" if previsao == 1 else "DESLIGAR"
    print(f"  Hora: {hora:02d}h, Dia: {dia} (0=Seg), Presença: {'Sim' if presenca_detectada else 'Não'} -> Sugestão: {status} a luz.")

acao_iluminacao(19, 3, 1) # 19h, quarta, com presença
acao_iluminacao(8, 1, 1)  # 8h, terça, com presença (dia claro)
acao_iluminacao(23, 5, 0) # 23h, sexta, sem presença
acao_iluminacao(6, 0, 1)  # 6h, segunda, com presença (amanhecendo)
print("\n" + "=" * 80 + "\n")