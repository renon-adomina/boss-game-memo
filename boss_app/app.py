import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "boss.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS boss_memos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_name TEXT NOT NULL,
            boss_name TEXT NOT NULL,
            memo TEXT,
            is_cleared INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def index():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    if request.method == 'POST':
        game_name = request.form.get('game_name')
        boss_name = request.form.get('boss_name')
        memo = request.form.get('memo')
        c.execute("INSERT INTO boss_memos (game_name, boss_name, memo) VALUES (?, ?, ?)",
                  (game_name, boss_name, memo))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    # --- 検索機能の追加 ---
    search_query = request.args.get('q') # URLの ?q=... を取得

    if search_query:
        # キーワードがある場合：ゲーム名かボス名に部分一致するものを検索
        # % はワイルドカード（前後の文字は何でもOKという意味）
        c.execute("""
            SELECT * FROM boss_memos 
            WHERE game_name LIKE ? OR boss_name LIKE ? 
            ORDER BY id DESC
        """, ('%' + search_query + '%', '%' + search_query + '%'))
    else:
        # 検索ワードがない場合：全件表示
        c.execute("SELECT * FROM boss_memos ORDER BY id DESC")
    
    memos = c.fetchall()
    conn.close()
    
    return render_template('index.html', memos=memos, search_query=search_query)

@app.route('/toggle/<int:id>')
def toggle_clear(id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT is_cleared FROM boss_memos WHERE id = ?", (id,))
    result = c.fetchone()
    if result:
        new_status = 1 if result[0] == 0 else 0
        c.execute("UPDATE boss_memos SET is_cleared = ? WHERE id = ?", (new_status, id))
        conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM boss_memos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)