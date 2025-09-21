import psycopg2

def get_connection():
    conn = psycopg2.connect(
        dbname="nom_de_ta_bd",
        user="ton_user",
        password="ton_mot_de_passe",
        host="localhost",
        port="5432"
    )
    return conn
import psycopg2
print(psycopg2.__version__)
