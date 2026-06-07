import sqlite3
import json

DB_FILE = "graphs.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS custom_graphs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            data TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_graph(name, data):
    """
    Saves or updates a graph.
    data should be a dict or a valid JSON string.
    """
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if isinstance(data, dict) or isinstance(data, list):
        data_str = json.dumps(data)
    else:
        data_str = str(data)
        
    cursor.execute(
        "INSERT INTO custom_graphs (name, data) VALUES (?, ?)",
        (name, data_str)
    )
    conn.commit()
    inserted_id = cursor.lastrowid
    conn.close()
    return inserted_id

def get_graphs():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, data FROM custom_graphs ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    graphs = []
    for r in rows:
        try:
            parsed_data = json.loads(r[2])
        except Exception:
            parsed_data = r[2]
        graphs.append({
            "id": r[0],
            "name": r[1],
            "data": parsed_data
        })
    return graphs

def get_graph_by_id(graph_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, data FROM custom_graphs WHERE id = ?", (graph_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        try:
            parsed_data = json.loads(row[2])
        except Exception:
            parsed_data = row[2]
        return {
            "id": row[0],
            "name": row[1],
            "data": parsed_data
        }
    return None

def delete_graph(graph_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM custom_graphs WHERE id = ?", (graph_id,))
    conn.commit()
    conn.close()
