from backend.domain import Member
from backend.common import Session

class MemberService:
    conn = Session.get_connection()

    try :
        with conn.cursor() as cursor:
            cursor.execute("select count(*) as cnt from members")
            count = cursor.fetchone()['cnt']
            print(f"시스템에 현재 등록된 회원수는 {count}명 입니다.")
    except:
        print("MemberService.load()메서드 오류발생...")

    finally:
        print("데이터베이스 접속 종료됨..")
        conn.close()