
import sqlite3


DATABASE_NAME = "chess_analysis.db"

def get_db_connection():
    """
    Estabelece e retorna uma conexão com o banco de dados SQLite.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row # Permite acessar colunas por nome
    return conn

def create_tables():
    """
    Cria as tabelas de dimensão e fato no banco de dados.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Tabela Dim_Jogador
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Dim_Jogador (
            id_jogador INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_jogador TEXT NOT NULL,
            fide_id TEXT UNIQUE,
            lichess_username TEXT UNIQUE,
            chesscom_username TEXT UNIQUE,
            fed TEXT,
            birth_year INTEGER,
            rating_std INTEGER,
            rating_rpd INTEGER,
            rating_blz INTEGER
        );
    """)

    # Tabela Dim_Oponente
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Dim_Oponente (
            id_oponente INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_oponente TEXT NOT NULL UNIQUE
        );
    """)

    # Tabela Dim_Abertura
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Dim_Abertura (
            id_abertura INTEGER PRIMARY KEY AUTOINCREMENT,
            eco TEXT NOT NULL UNIQUE,
            nome_abertura TEXT
        );
    """)

    # Tabela Dim_Evento
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Dim_Evento (
            id_evento INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_evento TEXT NOT NULL UNIQUE,
            site_evento TEXT
        );
    """)

    # Tabela Dim_Data
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Dim_Data (
            id_data INTEGER PRIMARY KEY AUTOINCREMENT,
            data_partida TEXT NOT NULL UNIQUE,
            ano INTEGER,
            mes INTEGER,
            dia INTEGER
        );
    """)

    # Tabela Fato_Partida
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Fato_Partida (
            id_partida INTEGER PRIMARY KEY AUTOINCREMENT,
            id_jogador INTEGER NOT NULL,
            id_oponente INTEGER NOT NULL,
            id_abertura INTEGER NOT NULL,
            id_evento INTEGER NOT NULL,
            id_data INTEGER NOT NULL,
            cor_jogador TEXT,
            resultado TEXT,
            round TEXT,
            full_pgn TEXT,
            FOREIGN KEY (id_jogador) REFERENCES Dim_Jogador(id_jogador),
            FOREIGN KEY (id_oponente) REFERENCES Dim_Oponente(id_oponente),
            FOREIGN KEY (id_abertura) REFERENCES Dim_Abertura(id_abertura),
            FOREIGN KEY (id_evento) REFERENCES Dim_Evento(id_evento),
            FOREIGN KEY (id_data) REFERENCES Dim_Data(id_data)
        );
    """)

    conn.commit()
    conn.close()
    print(f"Tabelas criadas ou já existentes no banco de dados \'{DATABASE_NAME}\'")

def create_analytical_view():
    """
    Cria uma view analítica que une todas as tabelas de dimensão e fato.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE VIEW IF NOT EXISTS View_Analise_Partidas AS
        SELECT
            fp.id_partida,
            dj.nome_jogador AS jogador_nome,
            dj.fide_id AS jogador_fide_id,
            dj.lichess_username AS jogador_lichess_username,
            dj.chesscom_username AS jogador_chesscom_username,
            dj.fed AS jogador_federacao,
            dj.birth_year AS jogador_ano_nascimento,
            dj.rating_std AS jogador_rating_standard,
            dj.rating_rpd AS jogador_rating_rapid,
            dj.rating_blz AS jogador_rating_blitz,
            do.nome_oponente AS oponente_nome,
            da.eco AS abertura_eco,
            da.nome_abertura AS abertura_nome,
            de.nome_evento AS evento_nome,
            de.site_evento AS evento_site,
            dd.data_partida AS partida_data,
            dd.ano AS partida_ano,
            dd.mes AS partida_mes,
            dd.dia AS partida_dia,
            fp.cor_jogador AS jogador_cor,
            fp.resultado AS partida_resultado,
            fp.round AS partida_round,
            fp.full_pgn
        FROM Fato_Partida fp
        JOIN Dim_Jogador dj ON fp.id_jogador = dj.id_jogador
        JOIN Dim_Oponente do ON fp.id_oponente = do.id_oponente
        JOIN Dim_Abertura da ON fp.id_abertura = da.id_abertura
        JOIN Dim_Evento de ON fp.id_evento = de.id_evento
        JOIN Dim_Data dd ON fp.id_data = dd.id_data;
    """)
    conn.commit()
    conn.close()
    print("View analítica \'View_Analise_Partidas\' criada ou já existente.")

def insert_dimension_data(table_name, data, unique_col):
    """
    Insere dados em uma tabela de dimensão, evitando duplicatas.
    Retorna o ID da dimensão inserida ou existente.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Verifica se o registro já existe
    pk_col = f"id_{table_name.lower().replace('dim_', '')}"
    cursor.execute(f"SELECT {pk_col} FROM {table_name} WHERE {unique_col} = ?", (data[unique_col],))
    result = cursor.fetchone()
    
    if result:
        conn.close()
        return result[0] # Retorna o ID existente
    
    # Se não existe, insere o novo registro
    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?" for _ in data.values()])
    
    cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", tuple(data.values()))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def insert_fato_partida(game_data):
    """
    Insere uma partida na tabela de fatos.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    columns = ", ".join(game_data.keys())
    placeholders = ", ".join(["?" for _ in game_data.values()])
    
    cursor.execute(f"INSERT INTO Fato_Partida ({columns}) VALUES ({placeholders})", tuple(game_data.values()))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    # Exemplo de uso:
    create_tables()
    
    # Inserir dados de exemplo
    player_id = insert_dimension_data(
        "Dim_Jogador", 
        {
            "nome_jogador": "Magnus Carlsen", 
            "fide_id": "1503014", 
            "lichess_username": "DrNykterstein",
            "chesscom_username": "magnuscarlsen",
            "fed": "NOR",
            "birth_year": 1990,
            "rating_std": 2830,
            "rating_rpd": 2800,
            "rating_blz": 2850
        },
        "fide_id"
    )
    
    opponent_id = insert_dimension_data("Dim_Oponente", {"nome_oponente": "Hikaru Nakamura"}, "nome_oponente")
    opening_id = insert_dimension_data("Dim_Abertura", {"eco": "C65", "nome_abertura": "Ruy Lopez, Berlin Defense"}, "eco")
    event_id = insert_dimension_data("Dim_Evento", {"nome_evento": "World Championship", "site_evento": "Dubai"}, "nome_evento")
    data_id = insert_dimension_data("Dim_Data", {"data_partida": "2023-10-26", "ano": 2023, "mes": 10, "dia": 26}, "data_partida")
    
    insert_fato_partida({
        "id_jogador": player_id,
        "id_oponente": opponent_id,
        "id_abertura": opening_id,
        "id_evento": event_id,
        "id_data": data_id,
        "cor_jogador": "White",
        "resultado": "Win",
        "round": "1",
        "full_pgn": "[Event \"World Championship\"]..."
    })
    
    print("Dados de exemplo inseridos.")
    

