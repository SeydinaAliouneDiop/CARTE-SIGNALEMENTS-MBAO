import folium

# Créer une carte centrée sur Zac Mbao
carte = folium.Map(location=[ 14.7304126, -17.3021447], zoom_start=16)

# Liste des points d'intérêt avec leurs coordonnées et descriptions
points = [
    {"nom": "galei seydina", "coord": [14.734631, -17.304445], "description": "cite finance"},
    {"nom": "galei baye eli", "coord": [14.736910, -17.304804], "description": "cite asecna."},
    {"nom": "Station galei khalifa", "coord": [14.736753, -17.304591], "description": "cite asecna."}
]

# Ajouter chaque point sur la carte
for point in points:
    folium.Marker(
        location=point["coord"],
        popup=f"<strong>{point['nom']}</strong><br>{point['description']}",
        icon=folium.Icon(color='blue')
    ).add_to(carte)

# Sauvegarder la carte dans un fichier HTML
carte.save("carte_zac_mbao.html")
print("Carte créée ✅ - Ouvre carte_zac_mbao.html dans ton navigateur")