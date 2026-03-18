import pymysql

def get_mysql_connection():
  return pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="acortador_db",
    cursorclass=pymysql.cursors.DictCursor
  )