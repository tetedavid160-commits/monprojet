from flask import Flask, render_template, request
import math
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "database.db"

def init_db():
    """Crée la base de données et les tables si elles n'existent pas."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Table 1 : Informations sur le bâtiment
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS toits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            adresse TEXT,
            orientation TEXT,
            inclinaison REAL,
            ville TEXT
        )
    ''')
    
    # Table 2 : Historique des simulations
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS simulations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            toit_id INTEGER,
            date_simul TEXT,
            rendement_perte REAL,
            perte_argent INTEGER,
            conseil TEXT,
            FOREIGN KEY (toit_id) REFERENCES toits(id)
        )
    ''')
    conn.commit()
    conn.close()


import math

import math

import math

def calcul_perte(orientation_toit, inclinaison_toit, latitude_user):
    """
    Calcul physique 3D réaliste avec retours correctifs personnalisés.
    - Évalue la vraie orientation optimale selon l'hémisphère.
    - Compare l'orientation et l'inclinaison saisies par rapport à l'optimum.
    - Donne des conseils précis d'amélioration.
    """
    
    abs_lat = abs(latitude_user)

    
    if latitude_user >= 0:
        orientation_optimale = "Sud"
        message_hemisphere = "Hémisphère Nord (Soleil passant au Sud)"
    else:
        orientation_optimale = "Nord"
        message_hemisphere = "Hémisphère Sud (Soleil passant au Nord)"

    
    if abs_lat < 15.0:
        inclinaison_optimale = max(10.0, round(abs_lat + 10.0, 1))
    else:
        inclinaison_optimale = min(round(abs_lat * 0.9, 1), 45.0)

    
    dico_azimut = {"Sud": 0, "Est": -90, "Ouest": 90, "Nord": 180}
    
    alpha_panneau = math.radians(inclinaison_toit)
    alpha_optimal = math.radians(inclinaison_optimale)
    gamma_panneau = math.radians(dico_azimut.get(orientation_toit, 0))
    gamma_optimal = math.radians(dico_azimut.get(orientation_optimale, 0))

    
    cos_theta = (math.sin(alpha_panneau) * math.sin(alpha_optimal) + 
                 math.cos(alpha_panneau) * math.cos(alpha_optimal) * math.cos(gamma_panneau - gamma_optimal))

    
    perte = round(100 - (max(0, cos_theta) * 100), 1)

    
    
    ecart_inclinaison = round(abs(inclinaison_toit - inclinaison_optimale), 1)
    orientation_correcte = (orientation_toit == orientation_optimale)

    
    if perte <= 10.0 and orientation_correcte and ecart_inclinaison <= 10:
        conseil = (
            f"🌟 **Excellente configuration !** Vos panneaux sont parfaitement placés "
            f"pour intercepter le rayonnement maximal à cette position géographique."
        )
    else:
        # RETOUR NÉGATIF / AVERTISSEMENT AVEC CORRECTIONS
        conseil = f"⚠️ **Rendement sous-optimal pour votre position ({message_hemisphere}).**<br><br>"
        conseil += f"<strong> Recommandations pour corriger votre installation :</strong><ul>"

        # Correction 1 : Orientation
        if not orientation_correcte:
            conseil += (
                f"<li><strong>Orientation :</strong> Vous êtes orienté <em>{orientation_toit}</em>. "
                f"L'idéal est d'orienter vos panneaux vers le <strong>Plein {orientation_optimale}</strong> "
                f"pour capter le soleil tout au long de la journée.</li>"
            )

        if ecart_inclinaison > 5.0:
            if inclinaison_toit > inclinaison_optimale:
                conseil += (
                    f"<li><strong>Inclinaison :</strong> Votre pente ({inclinaison_toit}°) est <strong>trop forte</strong>. "
                    f"Réduisez l'inclinaison pour vous rapprocher de <strong>{inclinaison_optimale}°</strong>.</li>"
                )
            else:
                conseil += (
                    f"<li><strong>Inclinaison :</strong> Votre pente ({inclinaison_toit}°) est <strong>trop faible</strong>. "
                    f"Redressez les panneaux avec des supports pour atteindre <strong>{inclinaison_optimale}°</strong>.</li>"
                )

        conseil += "</ul>"

    return perte, conseil, inclinaison_optimale

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # 1. Récupération des données du formulaire
        orientation = request.form.get('orientation')
        inclinaison = float(request.form.get('inclinaison', 0))
        ville = request.form.get('ville', 'Lomé')
        adresse = request.form.get('adresse', 'Non spécifiée')
        
        # Récupération des coordonnées GPS
        try:
            latitude = float(request.form.get('latitude', 6.13))
            longitude = float(request.form.get('longitude', 1.22))
        except ValueError:
            latitude = 6.13
            longitude = 1.22
        
        # 2. Calcul de la perte avec la latitude GPS
        perte, conseil, inclinaison_optimale = calcul_perte(orientation, inclinaison, latitude)
        
        # 3. Calcul de l'impact financier annuel (sur 1 an)
        # On estime une production optimale moyenne de 1400 kWh/an pour un panneau standard
        production_annuelle_optimale = 1400 
        prix_kwh_cfa = 125  # Prix moyen du kWh en Francs CFA
        
        # Le calcul : (production max * % de perte) * prix du kWh
        perte_financiere = int((production_annuelle_optimale * (perte / 100)) * prix_kwh_cfa)
        
        
        #  ENREGISTREMENT AUTOMATIQUE EN BDD (CORRIGÉ)
        
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            
            # Étape A : Insertion dans la table 'toits'
            cursor.execute('''
                INSERT INTO toits (adresse, orientation, inclinaison, ville)
                VALUES (?, ?, ?, ?)
            ''', (adresse, orientation, inclinaison, ville))
            
            toit_id = cursor.lastrowid
            
            # Récupération de la date et heure actuelles
            date_actuelle = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Étape B : Insertion dans la table 'simulations' avec les bonnes colonnes
            cursor.execute('''
                INSERT INTO simulations (toit_id, date_simul, rendement_perte, perte_argent, conseil)
                VALUES (?, ?, ?, ?, ?)
            ''', (toit_id, date_actuelle, perte, perte_financiere, conseil))
            
            conn.commit()
            conn.close()
            print("✅ Simulation enregistrée avec succès dans SQLite !")
        except Exception as e:
            print(f"❌ Erreur SQLite : {e}")
        # ==========================================
        
        # 5. Envoi des résultats à la page 'result.html'
        return render_template('result.html', 
                               perte=perte, 
                               conseil=conseil, 
                               orientation=orientation, 
                               inclinaison=inclinaison,
                               perte_financiere=perte_financiere,
                               optimum=inclinaison_optimale)
        
    return render_template('index.html', optimum=11.1)
@app.route('/dashboard')
def dashboard():
    """Page statistique pour le jury : Agrégation des données SQLite."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Compter le nombre total de simulations
    cursor.execute("SELECT COUNT(*) FROM simulations")
    total_simulations = cursor.fetchone()[0]
    
    # 2. Récupérer l'historique complet en liant la table 'toits' et 'simulations' (Une JOIN !)
    cursor.execute('''
        SELECT toits.adresse, toits.ville, toits.orientation, toits.inclinaison, 
               simulations.rendement_perte, simulations.perte_argent, simulations.date_simul
        FROM simulations
        JOIN toits ON simulations.toit_id = toits.id
        ORDER BY simulations.id DESC
    ''')
    historique = cursor.fetchall()
    
    # 3. Calculer la perte moyenne globale
    cursor.execute("SELECT AVG(rendement_perte) FROM simulations")
    perte_moyenne = cursor.fetchone()[0]
    perte_moyenne = round(perte_moyenne, 1) if perte_moyenne else 0
    
    conn.close()
    
    return render_template('dashboard.html', 
                           total=total_simulations, 
                           historique=historique, 
                           moyenne=perte_moyenne)


if __name__ == '__main__':
    init_db()  # Crée automatiquement la base de données au premier lancement
    print("Application SolarBuddy lancée sur http://127.0.0.1:5000")
    app.run(debug=True)