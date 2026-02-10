from flask import Flask, render_template, request, redirect, url_for, session
from backend.common import Session
from backend.domain import Board

app = Flask(__name__)
app.secret_key = 'rand_chat'

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    uid = request.form.get('uid')
    upw = request.form.get('upw')

    conn = Session.get_connection()
    try:
        with conn.cursor() as cursor:
            sql = 'SELECT id, name, uid, role FROM members WHERE uid = %s AND password = %s'
            cursor.execute(sql, (uid, upw))
            user = cursor.fetchone()

            if user:
                session['user_id'] = user['id']
                session['user_uid'] = user['uid']
                session['user_name'] = user['name']
                session['user_role'] = user['role']
                return redirect(url_for('index'))
            else:
                return "<script>alert('아이디 또는 비밀번호가 틀렸습니다.');history.back();</script>"
    finally:
        conn.close()

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/join', methods=['GET', 'POST'])
def join():
    if request.method == 'GET':
        return render_template('join.html')
    uid = request.form.get('uid')
    passwd = request.form.get('password')
    name = request.form.get('name')

    conn = Session.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('SELECT id FROM members WHERE uid = %s',(uid,))
            if cursor.fetchone():
                return "<script>alert('이미 존재하는 아이디입니다.');history.back();</script>"
            sql = 'INSERT INTO members (uid, password, name) VALUES (%s, %s, %s)'
            cursor.execute(sql, (uid, passwd, name))
            conn.commit()

            return "<script>alert('회원가입이 완료되었습니다.');location.href='/login';</script>"
    except Exception as e:
        print(f"회원가입 에러 : {e}")
        return "가입 중 오류가 발생했습니다. /n join()메서드를 확인하세요."
    finally:
        conn.close()

@app.route('/member_edit', methods=['GET', 'POST'])
def member_edit():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = Session.get_connection()
    try:
        with conn.cursor() as cursor:
            if request.method == 'GET':
                cursor.execute("SELECT * FROM members WHERE uid = %s", (session['user_id'],))
                user_info = cursor.fetchone()
                return render_template('member_edit.html', user_info=user_info)

            new_name = request.form.get('name')
            new_pw = request.form.get('password')

            if new_pw:
                sql = 'UPDATE members SET name = %s, password = %s WHERE id = %s'
                cursor.execute(sql, (new_name, new_pw, session['user_id']))
            else:
                sql = "UPDATE members SET name = %s WHERE id = %s"
                cursor.execute(sql, (new_name, session['user_id']))

            conn.commit()
            session['user_name'] = new_name
            return "<script>alert('정보가 수정되었습니다.'); location.href='/mypage';</script>"
    except Exception as e:
        print(f"회원수정 에러 : {e}")
        return "수정 중 오류가 발생했습니다. /n member_edit()메서드를 확인하세요."
    finally:
        conn.close()

@app.route('/mypage')
def mypage():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = Session.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM members WHERE id = %s", (session['user_id'],))
            user_info = cursor.fetchone()
            print(user_info)
            cursor.execute("SELECT count(*) as board_count FROM boards WHERE member_id = %s", (session['user_id'],))
            board_count = cursor.fetchone()['board_count']
            print(board_count)
            return render_template('mypage.html', user=user_info, board_count=board_count)
    finally:
        conn.close()

################################################### board
@app.route('/board')
def board_list():
    conn = Session.get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
                    SELECT b.*, m.name as writer_name
                    FROM boards b
                    JOIN members m ON b.member_id = m.id
                    ORDER BY b.id DESC
                    """
            cursor.execute(sql)
            rows = cursor.fetchall()
            boards = [Board.from_db(row) for row in rows]
            return render_template('board_list.html', boards=boards)
    finally:
        conn.close()
@app.route('/board/write', methods=['GET', 'POST'])
def board_write():
    if request.method == 'GET':
        if 'user_id' not in session:
            return "<script>alert('로그인 후 이용 가능합니다.');location.href='/login';</script>"
        return render_template('board_write.html')
    elif request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        member_id = session.get('user_id')

        conn = Session.get_connection()
        try:
            with conn.cursor() as cursor:
                sql = 'INSERT INTO boards (member_id, title, content) VALUES (%s, %s, %s)'
                cursor.execute(sql, (member_id, title, content))
                conn.commit()
            return redirect(url_for('board_list'))
        finally:
            conn.close()


@app.route('/')
def index():
    return render_template('main.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)