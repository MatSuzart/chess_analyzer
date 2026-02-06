# chess_analyzer/controllers/AnalysisController.py

import os
import sys
import pandas as pd
from services.db_service import create_tables, insert_dimension_data, insert_fato_partida, get_db_connection, create_analytical_view

# Adiciona os diretórios necessários ao path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Importa Configurações
from config import config

# Importa Services (Extração)

from services.chess_service import get_chesscom_games
from services.lichess_service import get_lichess_games

# Importa Models (Transformação)
from models.game_model import process_pgn_data

# Importa Analysis (Análise)
from analysis.eda_module import run_eda
from analysis.ml_module import run_ml

class AnalysisController:
    """
    Controlador principal que orquestra o pipeline de análise.
    """
    def __init__(self):
        self.player_name = config.PLAYER_NAME
        self.fide_id = config.FIDE_ID
        self.year = config.ANALYSIS_YEAR
        self.lichess_username = config.LICHESS_USERNAME
        self.chesscom_username = config.CHESSCOM_USERNAME
        self.output_csv = config.OUTPUT_CSV_NAME
        self.fide_data = None
        self.all_pgns = []
        self.df_games = None

    def run_analysis(self):
        """
        Executa o pipeline completo: Coleta -> Processamento -> Análise.
        """
        print("="*50)
        print(f"INICIANDO ANÁLISE PARA {self.player_name} ({self.year})")
        print("="*50)

        # 0. Inicializar Banco de Dados
        print("\n[FASE 0: INICIALIZAÇÃO] Criando tabelas no banco de dados...")
        create_tables()

        # 1. Coleta de Dados da FIDE (Service)
        # 1. Coleta de Dados da FIDE (Service) - Temporariamente hardcoded devido a bloqueio de scraping
        print("\n[FASE 1: EXTRAÇÃO] Usando dados FIDE hardcoded devido a bloqueio de scraping...")
        self.fide_data = {
            "fide_id": self.fide_id,
            "name": self.player_name,
            "fed": "NOR", # Exemplo
            "birth_year": 1990, # Exemplo
            "rating_std": 2830, # Exemplo
            "rating_rpd": 2800, # Exemplo
            "rating_blz": 2850 # Exemplo
        }
        if not self.fide_data:
            print("Erro: Dados FIDE hardcoded não definidos.")
            return

        # Inserir ou obter ID do jogador principal na Dim_Jogador
        self.player_db_id = insert_dimension_data(
            "Dim_Jogador",
            {
                "nome_jogador": self.fide_data.get("name"),
                "fide_id": self.fide_data.get("fide_id"),
                "lichess_username": self.lichess_username,
                "chesscom_username": self.chesscom_username,
                "fed": self.fide_data.get("fed"),
                "birth_year": self.fide_data.get("birth_year"),
                "rating_std": self.fide_data.get("rating_std"),
                "rating_rpd": self.fide_data.get("rating_rpd"),
                "rating_blz": self.fide_data.get("rating_blz")
            },
            "fide_id"
        )
        print(f"  -> Jogador principal (ID: {self.player_db_id}) inserido/atualizado na Dim_Jogador.")

        # 2. Coleta de Partidas (Services)
        self._collect_games()
        if not self.all_pgns:
            print("Aviso: Nenhuma partida encontrada nas plataformas.")
            return

        # 3. Processamento dos PGNs (Model)
        self._process_games()
        if self.df_games is None or self.df_games.empty:
            print("Erro: DataFrame de partidas vazio ou nulo após processamento.")
            return

        # 4. Análise de Dados (Analysis)
        self._run_analysis_modules()

        print("="*50)
        print("ANÁLISE CONCLUÍDA. Verifique os arquivos de saída.")
        print("="*50)



    def _collect_games(self):
        """
        Coleta partidas do Chess.com e Lichess.
        """
        print("\n[FASE 2: EXTRAÇÃO] Coletando partidas...")
        
        # Coleta Chess.com (Arquivos de Jogos)
        if self.chesscom_username:
            print(f"  -> Coletando partidas do Chess.com para {self.chesscom_username}...")
            self.all_pgns.extend(get_chesscom_games(self.chesscom_username, self.year))
            
        # Coleta Lichess
        if self.lichess_username:
            print(f"  -> Coletando partidas do Lichess para {self.lichess_username}...")
            self.all_pgns.extend(get_lichess_games(self.lichess_username, self.year))
            
        print(f"  -> Total de PGNs coletados: {len(self.all_pgns)}")

    def _process_games(self):
        """
        Processa os PGNs brutos em um DataFrame estruturado.
        """
        print("\n[FASE 3: TRANSFORMAÇÃO] Processando PGNs...")
        
        pgn_content = "\n\n\n".join(self.all_pgns)
        
        # O nome do jogador para o filtro deve ser o username da plataforma online
        # Usamos o username do Lichess como filtro, pois é o nome presente nos PGNs coletados
        # Se o Lichess não for usado, tenta o Chess.com
        player_name_for_filter = self.lichess_username if self.lichess_username else self.chesscom_username
        
        processed_games_list = process_pgn_data(pgn_content, player_name_for_filter)
        
        if not processed_games_list:
            print("  -> Aviso: Nenhuma partida foi processada com sucesso.")
            return

        # Inserir partidas no banco de dados
        print("  -> Inserindo partidas no banco de dados...")
        for game in processed_games_list:
            # Inserir ou obter IDs das dimensões
            opponent_id = insert_dimension_data("Dim_Oponente", {"nome_oponente": game["Opponent"]}, "nome_oponente")
            opening_id = insert_dimension_data("Dim_Abertura", {"eco": game["ECO"], "nome_abertura": game["OpeningName"]}, "eco")
            event_id = insert_dimension_data("Dim_Evento", {"nome_evento": game["Event"], "site_evento": game["Site"]}, "nome_evento")
            
            # Processar data para Dim_Data
            print("  -> Data PGN original: " + game["Date"])
            date_parts = game["Date"].replace(".", "-").split("-")
            print(f"  -> Date parts: {date_parts}")
            if len(date_parts) == 3:
                date_str = game["Date"]
                year, month, day = int(date_parts[0]), int(date_parts[1]), int(date_parts[2])
            else:
                # Caso a data não esteja no formato YYYY-MM-DD, usar valores padrão ou tratar
                date_str = "1900-01-01"
                year, month, day = 1900, 1, 1

            data_id = insert_dimension_data("Dim_Data", {"data_partida": date_str, "ano": year, "mes": month, "dia": day}, "data_partida")

            # Inserir na Fato_Partida
            insert_fato_partida({
                "id_jogador": self.player_db_id,
                "id_oponente": opponent_id,
                "id_abertura": opening_id,
                "id_evento": event_id,
                "id_data": data_id,
                "cor_jogador": game["PlayerColor"],
                "resultado": game["Result"],
                "round": game["Round"],
                "full_pgn": game["FullPGN"]
            })
        print(f"  -> {len(processed_games_list)} partidas inseridas no banco de dados.")

        # Criar View Analítica
        print("  -> Criando view analítica...")
        create_analytical_view()

        # Carregar do banco para análise (EDA/ML) a partir da view
        print("  -> Carregando dados para análise a partir da view...")
        conn = get_db_connection()
        self.df_games = pd.read_sql_query("""
            SELECT
                jogador_nome,
                jogador_fide_id,
                jogador_lichess_username,
                jogador_chesscom_username,
                jogador_federacao,
                jogador_ano_nascimento,
                jogador_rating_standard,
                jogador_rating_rapid,
                jogador_rating_blitz,
                oponente_nome AS Opponent,
                abertura_eco AS ECO,
                abertura_nome AS OpeningName,
                evento_nome AS Event,
                evento_site AS Site,
                partida_data AS Date,
                partida_ano AS Year,
                partida_mes AS Month,
                partida_dia AS Day,
                jogador_cor AS PlayerColor,
                partida_resultado AS Result,
                partida_round AS Round,
                full_pgn
            FROM View_Analise_Partidas
            WHERE jogador_fide_id = ? AND partida_ano = ?
        """, conn, params=(self.fide_data.get("fide_id"), self.year))
        conn.close()
        
        if self.df_games is not None and not self.df_games.empty:
            print(f"  -> DataFrame de partidas carregado do banco de dados. Total de partidas: {len(self.df_games)}")
            print(f"  -> Colunas do DataFrame: {self.df_games.columns.tolist()}")
        else:
            print("  -> Erro: DataFrame de partidas vazio ou nulo após carregamento do banco.")

    def _run_analysis_modules(self):
        """
        Executa os módulos de EDA e ML.
        """
        print("\n[FASE 4: ANÁLISE] Executando módulos de análise...")
        
        print("  -> Iniciando Análise Exploratória de Dados (EDA)...")
        run_eda(self.df_games)
        
        print("  -> Iniciando Análise de Machine Learning (ML)...")
        run_ml(self.df_games)
        
        print("  -> Análise concluída. Verifique os arquivos de saída (EDA e ML).")

if __name__ == "__main__":
    # Para rodar o controlador, o usuário deve executar o arquivo principal
    # que será criado no próximo passo.
    pass
