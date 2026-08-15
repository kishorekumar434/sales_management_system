from database import get_connection


def login(username, password):
    try:
        conn= get_connection()
        cursor=conn.cursor(dictionary=True)
        query="""SELECT * FROM users WHERE username=%s and password=%s"""
        cursor.execute(query,(username,password))

        user=cursor.fetchone()
    
        cursor.close()
        conn.close()
        return user
    except Exception as e:
        print(e)

# user=login('superadmin','super123')
# print(user)