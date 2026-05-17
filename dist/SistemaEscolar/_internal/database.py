import sqlite3
import os
import sys

# ================= CAMINHO DO BANCO =================
# Salva o banco em AppData\Local\SistemaEscolar
# Funciona tanto no PyCharm quanto instalado como .exe

def get_db_path():
    if getattr(sys, 'frozen', False):
        # Rodando como .exe instalado
        base = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
        pasta = os.path.join(base, "SistemaEscolar")
    else:
        # Rodando no PyCharm
        pasta = os.path.dirname(os.path.abspath(__file__))

    os.makedirs(pasta, exist_ok=True)
    return os.path.join(pasta, "estudantes.db")

DB_PATH = get_db_path()

# ================= CONEXÃO =================

def conectar():
    return sqlite3.connect(DB_PATH)

# ================= CRIAR TABELA =================

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estudantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            nacionalidade TEXT,
            geracao TEXT,
            acolhimento TEXT
        )
    """)
    conn.commit()
    conn.close()

# ================= INSERIR =================

def inserir(nome, nacionalidade, geracao, acolhimento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO estudantes (nome, nacionalidade, geracao, acolhimento)
        VALUES (?, ?, ?, ?)
    """, (nome, nacionalidade, geracao, acolhimento))
    conn.commit()
    conn.close()

# ================= LISTAR =================

def listar():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estudantes ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados

# ================= BUSCAR =================

def buscar(nome):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estudantes WHERE nome LIKE ?", ('%' + nome + '%',))
    dados = cursor.fetchall()
    conn.close()
    return dados

# ================= ATUALIZAR =================

def atualizar(id, nome, nacionalidade, geracao, acolhimento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE estudantes
        SET nome=?, nacionalidade=?, geracao=?, acolhimento=?
        WHERE id=?
    """, (nome, nacionalidade, geracao, acolhimento, id))
    conn.commit()
    conn.close()

# ================= EXCLUIR =================

def deletar(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM estudantes WHERE id = ?", (id,))
    conn.commit()
    conn.close()

# ================= GRÁFICO =================

def contar_por_nacionalidade():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT nacionalidade, COUNT(*)
        FROM estudantes
        WHERE nacionalidade IS NOT NULL AND nacionalidade != ''
        GROUP BY nacionalidade
        ORDER BY COUNT(*) DESC
    """)
    dados = cursor.fetchall()
    conn.close()
    return dados

# ================= NACIONALIDADES DISTINTAS =================

def listar_nacionalidades():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT nacionalidade FROM estudantes
        WHERE nacionalidade IS NOT NULL AND nacionalidade != ''
        ORDER BY nacionalidade
    """)
    dados = [row[0] for row in cursor.fetchall()]
    conn.close()
    return dados