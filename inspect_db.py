import sqlite3

DATABASE_NAME = "chess_analysis.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def inspect_table(table_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
    rows = cursor.fetchall()
    conn.close()
    print(f"\n--- Conteúdo da tabela {table_name} (primeiras 5 linhas) ---")
    if rows:
        for row in rows:
            print(dict(row))
    else:
        print("Tabela vazia.")

def inspect_view(view_name, fide_id, year):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"SELECT * FROM {view_name} WHERE jogador_fide_id = ? AND partida_ano = ? LIMIT 5"
    cursor.execute(query, (fide_id, year))
    rows = cursor.fetchall()
    conn.close()
    print(f"\n--- Conteúdo da view {view_name} para fide_id={fide_id}, ano={year} (primeiras 5 linhas) ---")
    if rows:
        for row in rows:
            print(dict(row))
    else:
        print("View vazia para os critérios fornecidos.")

def inspect_view_all(view_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"SELECT * FROM {view_name} LIMIT 5"
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    print(f"\n--- Conteúdo da view {view_name} (primeiras 5 linhas) ---")
    if rows:
        for row in rows:
            print(dict(row))
    else:
        print("View vazia.")

if __name__ == "__main__":
    inspect_table("Dim_Jogador")
    inspect_table("Fato_Partida")
    inspect_view_all("View_Analise_Partidas")
    inspect_view("View_Analise_Partidas", "1503014", 2023)
