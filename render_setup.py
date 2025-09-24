import psycopg2
from datetime import datetime

DATABASE_URL = "postgresql://zacmbao_user:R0BCjME39PJ76rahg51QL1qMmr0Pq89r@dpg-d386pcggjchc73cqoi30-a.frankfurt-postgres.render.com/zacmbao"

try:
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()

    # 🔹 Activer PostGIS
    cur.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
    conn.commit()
    print("✅ PostGIS activé")

    # 🔹 Créer table signalement si elle n'existe pas
    cur.execute("""
    CREATE TABLE IF NOT EXISTS signalement (
        id SERIAL PRIMARY KEY,
        type VARCHAR(50),
        description TEXT,
        photo TEXT,
        date TIMESTAMP
    );
    """)
    conn.commit()
    print("✅ Table 'signalement' prête")

    # 🔹 Ajouter colonne geom si absente
    cur.execute("""
    ALTER TABLE signalement
    ADD COLUMN IF NOT EXISTS geom geometry(Point, 4326);
    """)
    conn.commit()
    print("✅ Colonne 'geom' prête (geometry)")

    # 🔹 Convertir geom en geometry(Point,4326) si elle était encore geography
    cur.execute("""
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1 
            FROM information_schema.columns 
            WHERE table_name='signalement' AND column_name='geom' AND udt_name='geography'
        ) THEN
            ALTER TABLE signalement
            ALTER COLUMN geom TYPE geometry(Point,4326)
            USING ST_GeomFromText(ST_AsText(geom), 4326);
        END IF;
    END$$;
    """)
    conn.commit()
    print("✅ Colonne 'geom' convertie en geometry si nécessaire")

    # 🔹 Insérer un signalement test
    cur.execute("""
        INSERT INTO signalement (type, description, photo, date, geom)
        VALUES (
            %(type)s,
            %(description)s,
            %(photo)s,
            %(date)s,
            ST_GeomFromText('POINT(%(lon)s %(lat)s)', 4326)
        )
        RETURNING id;
    """, {
        "type": "Éclairage",
        "description": "Test final stable",
        "photo": None,
        "date": datetime.now(),
        "lat": 14.693783,
        "lon": -17.447920
    })
    signalement_id = cur.fetchone()[0]
    conn.commit()
    print(f"✅ Signalement inséré, id={signalement_id}")

    # 🔹 SELECT final avec cast pour éviter l'erreur ST_AsEWKB
    cur.execute("""
    SELECT id, type, description, photo, date, ST_AsEWKB(geom::geometry) AS geom
    FROM signalement
    ORDER BY id DESC
    LIMIT 5;
    """)
    rows = cur.fetchall()
    print("Aperçu des derniers signalements :")
    for row in rows:
        print(row)

except Exception as e:
    print("❌ Erreur :", e)

finally:
    cur.close()
    conn.close()
