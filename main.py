from flask import Flask, request, redirect, render_template_string, session
from datetime import datetime, timedelta
import random

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# --- Configuration ---
USERNAME = "Ruth24242404"
PASSWORD = "Lumiere24"
NOM_PROPRIETAIRE = "Ruth Dellave"
NUMERO_COMPTE = "IDN-8823-4455-9901"

# --- Données simulées ---
noms = ["Ali M.", "Sophie K.", "Jean-Paul", "Fatou D.", "Carlos R.", "Lina M.", "Nguyen T.", "Awa S.", "David B.", "Nadia L."]
villes = ["Jakarta", "Surabaya", "Bandung", "Medan", "Denpasar", "Yogyakarta", "Makassar", "Semarang"]
types = ["Virement vers", "Virement reçu de", "Paiement facture", "Courses", "Abonnement", "Import", "Retrait", "Versement"]

historique = []
date_actuelle = datetime.now()
for _ in range(53):
    type_op = random.choice(types)
    nom = random.choice(noms)
    montant = round(random.uniform(50, 5000), 2)
    if "vers" in type_op or "Paiement" in type_op or "Courses" in type_op or "Import" in type_op or "Retrait" in type_op:
        montant = -montant
    ville = random.choice(villes)
    date_op = date_actuelle - timedelta(days=random.randint(0, 1095))
    historique.append({
        "type": f"{type_op} {nom}",
        "montant": montant,
        "ville": ville,
        "date": date_op.strftime("%d/%m/%Y")
    })

solde = sum(op["montant"] for op in historique) + 25000000

# --- Pages HTML ---
login_page = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Connexion BII</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
            color: white;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
        }
        .container {
            background-color: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 0 30px rgba(0,0,0,0.3);
            width: 90%;
            max-width: 400px;
        }
        input, button {
            width: 100%;
            padding: 12px;
            margin: 10px 0;
            font-size: 16px;
            border-radius: 6px;
            border: none;
        }
        input {
            background-color: #ffffffcc;
            color: #000;
        }
        button {
            background-color: #ffd700;
            color: #000;
            font-weight: bold;
            cursor: pointer;
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
            padding: 10px;
            border-left: 5px solid #f5c6cb;
            margin-top: 10px;
            border-radius: 4px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>🔐 Connexion à BII</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Identifiant" required>
            <input type="password" name="password" placeholder="Mot de passe" required>
            <button type="submit">Se connecter</button>
        </form>
        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}
    </div>
</body>
</html>
"""

dashboard_page = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Tableau de bord BII</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #f4f6f9;
            margin: 0;
            padding: 20px;
        }
        .container {
            max-width: 900px;
            margin: auto;
        }
        .header {
            background: #002244;
            color: white;
            padding: 30px;
            border-radius: 10px;
            text-align: center;
            position: relative;
        }
        .logout {
            position: absolute;
            top: 20px;
            right: 20px;
        }
        .logout form button {
            background: #ff8080;
            color: white;
            padding: 8px 16px;
            border-radius: 6px;
            border: none;
            font-weight: bold;
            cursor: pointer;
        }
        .section {
            background: white;
            margin-top: 20px;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0,0,0,0.05);
        }
        input, button {
            width: 100%;
            padding: 10px;
            margin: 8px 0;
            border-radius: 5px;
            border: 1px solid #ccc;
            font-size: 16px;
        }
        button {
            background: #ffd700;
            color: black;
            font-weight: bold;
            cursor: pointer;
        }
        .message {
            background: #dff0d8;
            padding: 12px;
            margin-top: 10px;
            border-left: 5px solid #3c763d;
            border-radius: 4px;
        }
        ul {
            list-style: none;
            padding: 0;
        }
        li {
            padding: 8px 0;
            border-bottom: 1px solid #eee;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <form class="logout" method="POST" action="/logout">
                <button type="submit">Déconnexion</button>
            </form>
            <h1>🏦 Indonesian Investment Bank</h1>
            <h2>Bienvenue {{ nom }}</h2>
            <p><strong>Compte :</strong> {{ compte }}</p>
            <h3>Solde : <strong>${{ "{:,.2f}".format(solde) }}</strong></h3>
        </div>

        {% if message %}
        <div class="message">{{ message }}</div>
        {% endif %}

        <div class="section">
            <h3>💸 Effectuer un virement</h3>
            <form method="POST" action="/virement">
                <input type="text" name="rib" placeholder="RIB du destinataire" required>
                <input type="text" name="destinataire" placeholder="Nom du destinataire" required>
                <input type="number" step="0.01" name="montant" placeholder="Montant $" required>
                <button type="submit">Lancer le virement</button>
            </form>
        </div>

        <div class="section">
            <h3>📜 Historique des opérations</h3>
            <button onclick="toggleHistorique()" type="button">Afficher / Masquer</button>
            <div id="historiqueSection" style="display:none; margin-top:15px;">
                <ul>
                    {% for op in historique %}
                    <li><strong>{{ op.date }}</strong> — {{ op.type }} — <strong>${{ "{:,.2f}".format(op.montant) }}</strong> — {{ op.ville }}</li>
                    {% endfor %}
                </ul>
            </div>
        </div>
    </div>
    <script>
        function toggleHistorique() {
            const section = document.getElementById('historiqueSection');
            section.style.display = (section.style.display === 'none') ? 'block' : 'none';
        }
    </script>
</body>
</html>
"""

# --- Routes ---
@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] == USERNAME and request.form['password'] == PASSWORD:
            session['logged_in'] = True
            return redirect('/dashboard')
        error = "Identifiant ou mot de passe incorrect."
    return render_template_string(login_page, error=error)

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect('/')
    return render_template_string(dashboard_page, nom=NOM_PROPRIETAIRE, compte=NUMERO_COMPTE, solde=solde, historique=historique, message=request.args.get('message'))

@app.route('/virement', methods=['POST'])
def virement():
    if not session.get('logged_in'):
        return redirect('/')
    try:
        montant = float(request.form['montant'])
        destinataire = request.form['destinataire'].strip()
        rib = request.form['rib'].strip()
        if montant <= 0 or not destinataire or not rib:
            raise ValueError()
        message = f"💸 Virement de ${montant:,.2f} envoyé à {destinataire}."
    except:
        message = "❌ Saisie invalide."
    return redirect(f"/dashboard?message={message}")

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
