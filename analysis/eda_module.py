import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuração para evitar problemas de visualização em ambientes sem GUI
plt.switch_backend('Agg')

def run_eda(df):
    # O DataFrame já está carregado, vamos apenas garantir que não está vazio
    if df.empty:
        print("Erro: DataFrame de partidas vazio para EDA.")
        return

    # 1. Análise de Resultados
    total_games = len(df)
    wins = len(df[df["Result"] == "Win"])
    losses = len(df[df["Result"] == "Loss"])
    draws = len(df[df["Result"] == "Draw"])

    print(f"Total de Partidas: {total_games}")
    print(f"Vitórias: {wins} ({wins/total_games:.2%})")
    print(f"Derrotas: {losses} ({losses/total_games:.2%})")
    print(f"Empates: {draws} ({draws/total_games:.2%})")

    # 2. Análise de Derrotas por Abertura (ECO)
    df_losses = df[df["Result"] == "Loss"]
    if df_losses.empty:
        print("\nNão foram encontradas derrotas para análise de aberturas.")
        return

    # Contagem das aberturas (ECO) onde o jogador perdeu
    loss_counts = df_losses["ECO"].value_counts().nlargest(10) # Top 10 aberturas de derrota

    # Preparar o gráfico
    plt.figure(figsize=(12, 6))
    sns.barplot(x=loss_counts.index, y=loss_counts.values, palette="Reds_d")
    plt.title(f'Top 10 Aberturas (ECO) onde {df_losses["PlayerColor"].iloc[0]} Perdeu', fontsize=16)
    plt.xlabel('Código ECO da Abertura', fontsize=14)
    plt.ylabel('Número de Derrotas', fontsize=14)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    # Salvar o gráfico
    plt.savefig('top_losses_by_eco.png')
    print("\nGráfico de Top 10 Aberturas de Derrota salvo como 'top_losses_by_eco.png'")

    # 3. Análise de Derrotas por Nome da Abertura
    loss_name_counts = df_losses["OpeningName"].value_counts().nlargest(10)

    print("\nTop 10 Nomes de Aberturas de Derrota:")
    print(loss_name_counts)

    # 4. Análise de Derrotas por Cor
    loss_by_color = df_losses["PlayerColor"].value_counts()
    print("\nDerrotas por Cor:")
    print(loss_by_color)

    # 5. Análise de Derrotas por Oponente (Top 5)
    loss_by_opponent = df_losses["Opponent"].value_counts().nlargest(5)
    print("\nTop 5 Oponentes que Venceram:")
    print(loss_by_opponent)

    # 6. Análise de Derrotas por Evento (Top 5)
    loss_by_event = df_losses["Event"].value_counts().nlargest(5)
    print("\nTop 5 Eventos com Derrotas:")
    print(loss_by_event)

    # Salvar as principais descobertas em um arquivo de texto
    with open("eda_summary.txt", "w") as f:
        f.write("Resumo da Análise Exploratória de Dados (EDA)\n")
        f.write("==============================================\n\n")
        f.write(f"Total de Partidas: {total_games}\n")
        f.write(f"Vitórias: {wins} ({wins/total_games:.2%})\n")
        f.write(f"Derrotas: {losses} ({losses/total_games:.2%})\n")
        f.write(f"Empates: {draws} ({draws/total_games:.2%})\n\n")
    
        f.write("Derrotas por Cor:\n")
        f.write(loss_by_color.to_string() + "\n\n")
    
        f.write("Top 10 Aberturas (ECO) de Derrota:\n")
        f.write(loss_counts.to_string() + "\n\n")
    
        f.write("Top 10 Nomes de Aberturas de Derrota:\n")
        f.write(loss_name_counts.to_string() + "\n\n")
    
        f.write("Top 5 Oponentes que Venceram:\n")
        f.write(loss_by_opponent.to_string() + "\n\n")
    
        f.write("Top 5 Eventos com Derrotas:\n")
        f.write(loss_by_event.to_string() + "\n")

    print("\nResumo da EDA salvo em 'eda_summary.txt'")
