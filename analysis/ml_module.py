import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

def run_ml(df):
    # O DataFrame já está carregado, vamos apenas garantir que não está vazio
    if df.empty:
        print("Erro: DataFrame de partidas vazio para ML.")
        return

    # 1. Preparação dos Dados
    # Focar apenas em partidas decididas (Win/Loss) para a classificação binária
    df_decided = df[df["Result"].isin(["Win", "Loss"])].copy()

    if df_decided.empty:
        print("Não há partidas decididas (Vitória/Derrota) suficientes para o ML.")
        return

    # Feature Engineering: Combinar ECO e Cor para uma feature mais rica
    df_decided["ECO_Color"] = df_decided["ECO"] + '_' + df_decided["PlayerColor"]

    # Variável Target (Y): 1 para Loss (o que queremos prever), 0 para Win
    df_decided["Target"] = df_decided["Result"].apply(lambda x: 1 if x == "Loss" else 0)

    # Features (X): Usar a feature combinada ECO_Color
    X = df_decided[['ECO_Color']]
    y = df_decided['Target']

    # Codificação One-Hot para a feature categórica
    X_encoded = pd.get_dummies(X, columns=['ECO_Color'], drop_first=False)

    # 2. Treinamento do Modelo (Regressão Logística)
    # Devido ao tamanho do dataset, não faremos split, mas treinaremos no dataset completo
    # O objetivo é mais a interpretação do que a performance preditiva
    model = LogisticRegression(solver='liblinear', random_state=42)
    model.fit(X_encoded, y)

    # 3. Interpretação dos Coeficientes
    # O coeficiente positivo indica maior probabilidade de ser a classe 'Loss' (1)
    # O coeficiente negativo indica maior probabilidade de ser a classe 'Win' (0)
    feature_names = X_encoded.columns
    coefficients = model.coef_[0]

    # Criar um DataFrame para facilitar a visualização
    coef_df = pd.DataFrame({
    'Feature': feature_names,
    'Coefficient': coefficients,
    'Odds_Ratio': np.exp(coefficients)
})

    # Filtrar apenas as aberturas onde a probabilidade de perda é maior (Coeficiente > 0)
    # e ordenar para ver as mais "perigosas"
    loss_openings = coef_df[coef_df['Coefficient'] > 0].sort_values(by='Coefficient', ascending=False)

    # 4. Salvar Resultados
    with open("ml_analysis_results.txt", "w") as f:
        f.write("Análise do Modelo de Machine Learning (Regressão Logística)\n")
        f.write("==========================================================\n\n")
        f.write("O modelo usa a combinação Abertura (ECO) + Cor para prever o resultado (Perda=1, Vitória=0).\n")
        f.write("Coeficientes positivos indicam maior probabilidade de PERDA.\n")
        f.write("Odds Ratio (e^Coeficiente) indica o aumento da chance de perda para aquela abertura/cor.\n\n")
    
        f.write("Aberturas com Maior Probabilidade de Perda (Coeficiente > 0):\n")
        f.write(loss_openings.to_string(index=False) + "\n\n")
    
        f.write("Todos os Coeficientes:\n")
        f.write(coef_df.sort_values(by='Coefficient', ascending=False).to_string(index=False) + "\n")

    print("Análise do ML salva em 'ml_analysis_results.txt'")

    # O modelo de Regressão Logística é usado para interpretar a influência de cada abertura/cor
    # no resultado (Vitória/Derrota). A performance preditiva não é o foco.
    pass
