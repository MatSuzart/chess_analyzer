import argparse
import sys
import os
import pandas as pd

# Adiciona o diretório 'src' ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Importa os módulos de Coleta de Dados
from fide_scraper import get_fide_data # Usando o scraper que funciona
from chesscom_published_api import get_chesscom_published_games # Nova API de dados publicados
from lichess_api import get_lichess_games # API antiga, mas funcional

# Importa os módulos de Processamento e Análise
from process_pgn import process_pgn_data
from eda_script import run_eda
from ml_script import run_ml

def main():
    """
    Função principal que orquestra todo o pipeline de análise.
    """
    # 1. Configuração de Argumentos
    parser = argparse.ArgumentParser(description="Analisador de Performance de Jogadores de Xadrez.")
    parser.add_argument("--player_name", required=True, help="Nome completo do jogador (ex: 'Carlsen, Magnus').")
    parser.add_argument("--fide_id", help="ID FIDE do jogador (opcional, mas recomendado).")
    parser.add_argument("--year", type=int, required=True, help="Ano para análise (ex: 2023).")
    parser.add_argument("--chesscom_tournament_slug", help="Slug do torneio do Chess.com (ex: 'world-blitz-championship-2023').")
    
    args = parser.parse_args()
    
    player_name = args.player_name
    fide_id = args.fide_id
    year = args.year
    
    print(f"Iniciando análise para {player_name} ({fide_id if fide_id else 'Sem ID FIDE'}) no ano {year}...")
    
    # 2. Coleta de Dados da FIDE (Usando o scraping)
    fide_data = get_fide_data(player_name, fide_id)
    if not fide_data:
        print("Erro: Não foi possível obter dados da FIDE.")
        return

    # 3. Coleta de Partidas
    all_pgns = []
    
    # **IMPORTANTE:** Para a coleta do Chess.com e Lichess, o usuário deve fornecer os usernames/slugs.
    # Para fins de teste, vamos usar o slug do torneio de Carlsen e o username do Lichess.
    
    chesscom_tournament_slug = args.chesscom_tournament_slug
    lichess_username = "DrNykterstein" # Mantido para teste
    
    # Coleta partidas do Chess.com (usando a API de dados publicados)
    if chesscom_tournament_slug:
        print(f"Tentando coletar partidas do torneio Chess.com: {chesscom_tournament_slug}...")
        all_pgns.extend(get_chesscom_published_games(chesscom_tournament_slug))
        
    # Coleta partidas do Lichess
    if lichess_username:
        print(f"Tentando coletar partidas do Lichess para {lichess_username}...")
        all_pgns.extend(get_lichess_games(lichess_username, year))
        
    if not all_pgns:
        print("Aviso: Nenhuma partida encontrada nas plataformas.")
        return
        
    # 4. Processamento dos PGNs
    # Concatena todos os PGNs em uma única string para o processador
    pgn_content = "\n\n\n".join(all_pgns)
    
    # O nome do jogador para o processamento deve ser o username da plataforma online
    # Usamos o username do Lichess para o filtro, pois é o que está sendo usado para a coleta
    player_name_for_filter = lichess_username 
    
    df_games = process_pgn_data(pgn_content, player_name_for_filter)
    
    # 5. Análise de Dados (EDA e ML)
    if df_games is not None and not df_games.empty:
        # Salva o DataFrame para que os scripts de EDA/ML possam lê-lo (se necessário)
        player_name_fide = fide_data.get('name', player_name)
        output_csv = f"{player_name_fide.replace(', ', '_').replace(' ', '_')}_{year}_games.csv"
        df_games.drop_duplicates(subset=["FullPGN"], inplace=True)
        df_games.to_csv(output_csv, index=False)
        print(f"\nDataFrame de partidas salvo em '{output_csv}'. Total de partidas: {len(df_games)}")
        
        print("\nIniciando Análise Exploratória de Dados (EDA)...")
        run_eda(df_games)
        
        print("\nIniciando Análise de Machine Learning (ML)...")
        run_ml(df_games)
        
        print("\nAnálise concluída. Verifique os arquivos de saída (EDA e ML).")
    else:
        print("Erro: DataFrame de partidas vazio ou nulo.")

if __name__ == "__main__":
    main()
