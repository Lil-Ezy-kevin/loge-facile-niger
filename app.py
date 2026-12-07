import os
import sys
import uuid
import hmac
import time
import threading
from urllib.parse import urlparse

# Fix encodage UTF-8 sur Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    os.environ['PYTHONUTF8'] = '1'

from flask import Flask, request, jsonify, session, redirect, url_for, render_template, render_template_string
from werkzeug.utils import secure_filename
from config import Config
from database import get_db, init_db
from notifications import (
    notifier_nouvelle_demande, notifier_nouvelle_proposition,
    notifier_whatsapp_demande, notifier_whatsapp_proposition
)

def _safe_makedirs(p):
    # Sur Vercel le disque est en lecture seule : on ne doit pas faire planter l'app
    try:
        os.makedirs(p, exist_ok=True)
    except OSError as e:
        print("makedirs ignore:", e)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static'),
    static_url_path='/static'
)
app.config['JSON_AS_ASCII'] = False
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=bool(os.environ.get('RENDER') or os.environ.get('VERCEL')),
)

_HITS = {}
_LOCK = threading.Lock()

def _too_many(cle, limite, fenetre):
    maintenant = time.time()
    with _LOCK:
        recents = [t for t in _HITS.get(cle, []) if maintenant - t < fenetre]
        bloque = len(recents) >= limite
        if not bloque:
            recents.append(maintenant)
        _HITS[cle] = recents
        return bloque

def _ip_client():
    # Render ajoute l'IP reelle a droite de X-Forwarded-For
    xff = request.headers.get('X-Forwarded-For', '')
    if xff:
        return xff.split(',')[-1].strip()
    return request.remote_addr or 'inconnu'

@app.before_request
def _controles_entree():
    chemin = request.path
    if request.method == 'POST' and chemin == '/admin/login':
        if _too_many('login:' + _ip_client(), 5, 900):
            return 'Trop de tentatives. Reessayez dans 15 minutes.', 429
    if request.method == 'POST' and chemin in ('/api/demande', '/api/proposition'):
        if _too_many(chemin + ':' + _ip_client(), 10, 600):
            return jsonify({'success': False, 'message': "Trop d'envois. Reessayez dans quelques minutes."}), 429
    if request.method in ('POST', 'DELETE') and chemin.startswith('/admin/api/'):
        origine = request.headers.get('Origin')
        if origine and urlparse(origine).netloc != request.host:
            return jsonify({'success': False, 'message': 'Requete refusee.'}), 403

@app.after_request
def _entetes_securite(reponse):
    reponse.headers['X-Content-Type-Options'] = 'nosniff'
    reponse.headers['X-Frame-Options'] = 'DENY'
    reponse.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    reponse.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
    return reponse

_safe_makedirs(Config.UPLOAD_FOLDER)
try:
    init_db()
except Exception as _e:
    print("DB init:", _e)

# --- HELPERS --------------------------------------------------------------------

def extension_autorisee(nom):
    ext = nom.rsplit('.', 1)[-1].lower() if '.' in nom else ''
    return ext in Config.ALLOWED_EXTENSIONS

MAX_OCTETS_FICHIER = 40 * 1024 * 1024

def detecter_type(fichier):
    # Verifie le contenu reel du fichier, pas seulement son nom
    tete = fichier.read(16)
    fichier.seek(0)
    if tete[:3] == b'\xff\xd8\xff': return 'jpg', 'image'
    if tete[:8] == b'\x89PNG\r\n\x1a\n': return 'png', 'image'
    if tete[:6] in (b'GIF87a', b'GIF89a'): return 'gif', 'image'
    if tete[:4] == b'RIFF' and tete[8:12] == b'WEBP': return 'webp', 'image'
    if tete[:4] == b'RIFF' and tete[8:12] == b'AVI ': return 'avi', 'video'
    if tete[4:8] == b'ftyp':
        marque = tete[8:12]
        # Photos iPhone en HEIC : non lisibles par le navigateur
        if marque in (b'heic', b'heix', b'heim', b'heis', b'mif1', b'msf1'):
            return None, None
        return 'mp4', 'video'
    return None, None

def sauvegarder_fichier(fichier):
    if not fichier or not fichier.filename:
        return None, None
    fichier.seek(0, os.SEEK_END)
    taille = fichier.tell()
    fichier.seek(0)
    if taille == 0 or taille > MAX_OCTETS_FICHIER:
        return None, None
    ext, type_f = detecter_type(fichier)
    if not ext:
        return None, None
    nom_unique = uuid.uuid4().hex + '.' + ext
    fichier.save(os.path.join(Config.UPLOAD_FOLDER, nom_unique))
    return nom_unique, type_f

# --- FRONTEND --------------------------------------------------------------------

@app.route('/')
def index():
    return app.send_static_file('index.html')

# --- API PUBLIQUE : LOGEMENTS ----------------------------------------------------

@app.route('/annonces')
def annonces():
    return app.send_static_file('annonces.html')

@app.route('/logement/<int:id>')
def detail(id):
    return app.send_static_file('detail.html')

@app.route('/api/logement/<int:id>')
def api_logement_single(id):
    conn = get_db()
    log = conn.execute('SELECT * FROM logements WHERE id=? AND disponible=1', (id,)).fetchone()
    if not log:
        conn.close()
        return jsonify({'success': False, 'message': 'Logement introuvable'}), 404
    photos = conn.execute('SELECT * FROM logement_photos WHERE logement_id=?', (id,)).fetchall()
    conn.close()
    photos_list = [{'url': '/static/uploads/' + p['nom_fichier'], 'type': p['type_fichier'],
                    'principale': bool(p['est_principale'])} for p in photos]
    return jsonify({'success': True, 'logement': {
        'id': log['id'], 'titre': log['titre'], 'type_logement': log['type_logement'],
        'quartier': log['quartier'], 'ville': log['ville'], 'loyer': log['loyer'],
        'transaction': log['transaction_type'] or 'location',
        'description': log['description'], 'nb_pieces': log['nb_pieces'], 'surface': log['surface'],
        'meuble': bool(log['meuble']), 'contact_bailleur': log['contact_bailleur'],
        'telephone_bailleur': log['telephone_bailleur'],
        'date_publication': log['date_publication'], 'photos': photos_list}})

@app.route('/api/logements')
def api_logements():
    """Retourne tous les logements publies et disponibles."""
    conn = get_db()
    logements = conn.execute('''
        SELECT l.*,
               GROUP_CONCAT(p.nom_fichier || '|' || p.type_fichier || '|' || p.est_principale) as photos_raw
        FROM logements l
        LEFT JOIN logement_photos p ON p.logement_id = l.id
        WHERE l.disponible = 1
        GROUP BY l.id
        ORDER BY l.date_publication DESC
    ''').fetchall()
    conn.close()

    result = []
    for l in logements:
        photos = []
        if l['photos_raw']:
            for item in l['photos_raw'].split(','):
                parts = item.split('|')
                if len(parts) == 3:
                    photos.append({
                        'nom': parts[0],
                        'type': parts[1],
                        'principale': parts[2] == '1',
                        'url': f"/static/uploads/{parts[0]}"
                    })
        result.append({
            'id': l['id'],
            'titre': l['titre'],
            'type_logement': l['type_logement'],
            'quartier': l['quartier'],
            'ville': l['ville'],
            'loyer': l['loyer'],
            'transaction': l['transaction_type'] or 'location',
            'description': l['description'],
            'nb_pieces': l['nb_pieces'],
            'surface': l['surface'],
            'meuble': bool(l['meuble']),
            'photos': photos,
            'date_publication': l['date_publication']
        })
    return jsonify(result)

# --- API : DEMANDE LOCATAIRE -----------------------------------------------------

@app.route('/api/demande', methods=['POST'])
def soumettre_demande():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Donnees manquantes.'}), 400
        nom = data.get('nom', '').strip()
        telephone = data.get('telephone', '').strip()
        if not nom or not telephone:
            return jsonify({'success': False, 'message': 'Nom et telephone obligatoires.'}), 400
        conn = get_db()
        conn.execute(
            'INSERT INTO demandes (nom,telephone,email,type_logement,budget,quartier,precisions) VALUES (?,?,?,?,?,?,?)',
            (nom, telephone, data.get('email',''), data.get('type_logement',''),
             data.get('budget',''), data.get('quartier',''), data.get('precisions',''))
        )
        conn.commit()
        conn.close()
        notifier_nouvelle_demande(data)
        notifier_whatsapp_demande(data)
        return jsonify({'success': True, 'message': 'Demande envoyee !'})
    except Exception as e:
        print(f"[ERREUR demande] {e}")
        return jsonify({'success': False, 'message': 'Erreur serveur.'}), 500

# --- API : PROPOSITION PROPRIETAIRE ---------------------------------------------

@app.route('/api/proposition', methods=['POST'])
def soumettre_proposition():
    try:
        nom = request.form.get('nom', '').strip()
        telephone = request.form.get('telephone', '').strip()
        if not nom or not telephone:
            return jsonify({'success': False, 'message': 'Nom et telephone obligatoires.'}), 400
        data = {
            'nom': nom, 'telephone': telephone,
            'type_logement': request.form.get('type_logement', ''),
            'quartier': request.form.get('quartier', ''),
            'loyer': request.form.get('loyer', ''),
            'description': request.form.get('description', ''),
            'transaction': 'vente' if request.form.get('transaction') == 'vente' else 'location',
        }
        conn = get_db()
        cursor = conn.execute(
            'INSERT INTO propositions (nom,telephone,type_logement,quartier,loyer,description,transaction_type) VALUES (?,?,?,?,?,?,?)',
            (data['nom'], data['telephone'], data['type_logement'],
             data['quartier'], data['loyer'], data['description'], data['transaction'])
        )
        prop_id = cursor.lastrowid
        fichiers_uploades = []
        for fichier in request.files.getlist('fichiers')[:10]:
            nom_f, type_f = sauvegarder_fichier(fichier)
            if nom_f:
                conn.execute('INSERT INTO fichiers (proposition_id,nom_fichier,type_fichier) VALUES (?,?,?)',
                             (prop_id, nom_f, type_f))
                fichiers_uploades.append({'nom': nom_f, 'type': type_f})
        conn.commit()
        conn.close()
        notifier_nouvelle_proposition(data, fichiers_uploades)
        notifier_whatsapp_proposition(data, len(fichiers_uploades))
        return jsonify({'success': True, 'message': 'Proposition soumise !'})
    except Exception as e:
        print(f"[ERREUR proposition] {e}")
        return jsonify({'success': False, 'message': 'Erreur serveur.'}), 500

# --- ADMIN : AUTH ----------------------------------------------------------------

# login -> templates/login.html

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        if (request.form.get('username') == Config.ADMIN_USERNAME and
                hmac.compare_digest(request.form.get('password', ''), Config.ADMIN_PASSWORD)):
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        error = 'Identifiants incorrects.'
    return render_template("login.html", error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))

# --- ADMIN : DASHBOARD ----------------------------------------------------------

# dashboard -> templates/dashboard.html

@app.route('/admin')
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    try:
        return _dashboard_view()
    except Exception as e:
        import traceback; traceback.print_exc()
        return '<h2>Erreur dashboard</h2><pre>Erreur interne - voir les journaux Render</pre><a href="/admin/login">Retour</a>', 500

def _dashboard_view():
    conn = get_db()
    demandes = conn.execute('SELECT * FROM demandes ORDER BY date_soumission DESC').fetchall()
    propositions = conn.execute('''
        SELECT p.*, COUNT(f.id) as nb_fichiers FROM propositions p
        LEFT JOIN fichiers f ON f.proposition_id = p.id
        GROUP BY p.id ORDER BY p.date_soumission DESC
    ''').fetchall()
    logements_raw = conn.execute('''
        SELECT l.*,
               COUNT(DISTINCT p.id) as nb_photos,
               MAX(CASE WHEN p.est_principale=1 THEN p.nom_fichier END) as photo_principale,
               MIN(p.nom_fichier) as premiere_photo
        FROM logements l
        LEFT JOIN logement_photos p ON p.logement_id = l.id
        GROUP BY l.id ORDER BY l.date_publication DESC
    ''').fetchall()

    # Enrichir photo_principale
    logements = []
    for l in logements_raw:
        d = dict(l)
        d['photo_principale'] = d['photo_principale'] or d['premiere_photo']
        logements.append(d)

    nb_nouvelles = conn.execute("SELECT COUNT(*) FROM demandes WHERE statut='nouveau'").fetchone()[0]
    nb_attente   = conn.execute("SELECT COUNT(*) FROM propositions WHERE statut='en_attente'").fetchone()[0]
    conn.close()
    return render_template("dashboard.html",
        demandes=demandes, propositions=propositions, logements=logements,
        nb_demandes=len(demandes), nb_nouvelles=nb_nouvelles,
        nb_propositions=len(propositions), nb_attente=nb_attente,
        nb_logements=len(logements))

# --- ADMIN : API LOGEMENTS -------------------------------------------------------

@app.route('/admin/api/logement', methods=['POST'])
def admin_publier_logement():
    if not session.get('admin'):
        return jsonify({'success': False}), 401
    try:
        titre = request.form.get('titre', '').strip()
        if not titre:
            return jsonify({'success': False, 'message': 'Titre obligatoire.'})
        conn = get_db()
        cursor = conn.execute('''
            INSERT INTO logements (titre, type_logement, quartier, ville, loyer, description,
                                   nb_pieces, surface, meuble, contact_bailleur, telephone_bailleur, proposition_id, transaction_type)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''', (titre,
              request.form.get('type_logement', ''),
              request.form.get('quartier', ''),
              request.form.get('ville', 'Agadez'),
              request.form.get('loyer', ''),
              request.form.get('description', ''),
              request.form.get('nb_pieces', ''),
              request.form.get('surface', ''),
              1 if request.form.get('meuble') == '1' else 0,
              request.form.get('contact_bailleur', ''),
              request.form.get('telephone_bailleur', ''),
              request.form.get('proposition_id') or None,
              'vente' if request.form.get('transaction') == 'vente' else 'location'))
        log_id = cursor.lastrowid
        est_premier = True
        for fichier in request.files.getlist('fichiers')[:10]:
            nom_f, type_f = sauvegarder_fichier(fichier)
            if nom_f:
                conn.execute('INSERT INTO logement_photos (logement_id, nom_fichier, type_fichier, est_principale) VALUES (?,?,?,?)',
                             (log_id, nom_f, type_f, 1 if est_premier else 0))
                est_premier = False
        # Marquer la proposition comme publiee
        prop_id = request.form.get('proposition_id')
        if prop_id:
            conn.execute("UPDATE propositions SET statut='publie' WHERE id=?", (prop_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"[ERREUR publier logement] {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/api/logement/<int:id>/disponible', methods=['POST'])
def admin_toggle_disponible(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    data = request.get_json()
    conn = get_db()
    conn.execute('UPDATE logements SET disponible=? WHERE id=?', (data.get('disponible', 1), id))
    conn.commit(); conn.close()
    return jsonify({'success': True})

@app.route('/admin/api/logement/<int:id>/data')
def admin_logement_data(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db()
    l = conn.execute('SELECT * FROM logements WHERE id=?', (id,)).fetchone()
    conn.close()
    if not l: return jsonify({'success': False}), 404
    return jsonify({'success': True, 'data': {
        'id': l['id'], 'titre': l['titre'] or '', 'type': l['type_logement'] or '',
        'quartier': l['quartier'] or '', 'ville': l['ville'] or 'Agadez',
        'loyer': l['loyer'] or '', 'surface': l['surface'] or '', 'nb_pieces': l['nb_pieces'] or '',
        'meuble': bool(l['meuble']), 'description': l['description'] or '',
        'contact_bailleur': l['contact_bailleur'] or '', 'telephone': l['telephone_bailleur'] or '',
        'transaction': l['transaction_type'] or 'location'}})

@app.route('/admin/api/logement/<int:id>/modifier', methods=['POST'])
def admin_modifier_logement(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    titre = request.form.get('titre', '').strip()
    if not titre: return jsonify({'success': False, 'message': 'Titre obligatoire.'})
    conn = get_db()
    conn.execute('''UPDATE logements SET titre=?, type_logement=?, quartier=?, ville=?, loyer=?,
                    description=?, nb_pieces=?, surface=?, meuble=?, contact_bailleur=?,
                    telephone_bailleur=?, transaction_type=? WHERE id=?''',
                 (titre, request.form.get('type_logement', ''), request.form.get('quartier', ''),
                  request.form.get('ville', 'Agadez'), request.form.get('loyer', ''),
                  request.form.get('description', ''), request.form.get('nb_pieces', ''),
                  request.form.get('surface', ''), 1 if request.form.get('meuble') == '1' else 0,
                  request.form.get('contact_bailleur', ''), request.form.get('telephone_bailleur', ''),
                  'vente' if request.form.get('transaction') == 'vente' else 'location', id))
    existe = conn.execute('SELECT COUNT(*) FROM logement_photos WHERE logement_id=?', (id,)).fetchone()[0]
    for fichier in request.files.getlist('fichiers')[:10]:
        nom_f, type_f = sauvegarder_fichier(fichier)
        if nom_f:
            conn.execute('INSERT INTO logement_photos (logement_id,nom_fichier,type_fichier,est_principale) VALUES (?,?,?,?)',
                         (id, nom_f, type_f, 1 if existe == 0 else 0))
            existe += 1
    conn.commit(); conn.close()
    return jsonify({'success': True})

@app.route('/admin/api/logement/<int:id>', methods=['DELETE'])
def admin_supprimer_logement(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db()
    photos = conn.execute('SELECT nom_fichier FROM logement_photos WHERE logement_id=?', (id,)).fetchall()
    for p in photos:
        chemin = os.path.join(Config.UPLOAD_FOLDER, p['nom_fichier'])
        if os.path.exists(chemin): os.remove(chemin)
    conn.execute('DELETE FROM logement_photos WHERE logement_id=?', (id,))
    conn.execute('DELETE FROM logements WHERE id=?', (id,))
    conn.commit(); conn.close()
    return jsonify({'success': True})

@app.route('/admin/api/proposition/<int:id>/data')
def admin_get_proposition_data(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db()
    p = conn.execute('SELECT * FROM propositions WHERE id=?', (id,)).fetchone()
    conn.close()
    if not p: return jsonify({'success': False})
    return jsonify({'success': True, 'data': {
        'id': p['id'], 'nom': p['nom'], 'telephone': p['telephone'],
        'type': p['type_logement'], 'quartier': p['quartier'],
        'loyer': p['loyer'], 'description': p['description'],
        'transaction': p['transaction_type'] or 'location'
    }})

# --- ADMIN : ACTIONS DEMANDES / PROPOSITIONS ------------------------------------

@app.route('/admin/api/demande/<int:id>/statut', methods=['POST'])
def admin_statut_demande(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db()
    conn.execute('UPDATE demandes SET statut=? WHERE id=?', (request.get_json().get('statut'), id))
    conn.commit(); conn.close()
    return jsonify({'success': True})

@app.route('/admin/api/demande/<int:id>', methods=['DELETE'])
def admin_supprimer_demande(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db(); conn.execute('DELETE FROM demandes WHERE id=?', (id,)); conn.commit(); conn.close()
    return jsonify({'success': True})

@app.route('/admin/api/proposition/<int:id>/statut', methods=['POST'])
def admin_statut_proposition(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db()
    conn.execute('UPDATE propositions SET statut=? WHERE id=?', (request.get_json().get('statut'), id))
    conn.commit(); conn.close()
    return jsonify({'success': True})

@app.route('/admin/api/proposition/<int:id>', methods=['DELETE'])
def admin_supprimer_proposition(id):
    if not session.get('admin'): return jsonify({'success': False}), 401
    conn = get_db()
    for f in conn.execute('SELECT nom_fichier FROM fichiers WHERE proposition_id=?', (id,)).fetchall():
        chemin = os.path.join(Config.UPLOAD_FOLDER, f['nom_fichier'])
        if os.path.exists(chemin): os.remove(chemin)
    conn.execute('DELETE FROM fichiers WHERE proposition_id=?', (id,))
    conn.execute('DELETE FROM propositions WHERE id=?', (id,))
    conn.commit(); conn.close()
    return jsonify({'success': True})

# --- ADMIN : VOIR FICHIERS -------------------------------------------------------

# fichiers -> templates/fichiers.html

@app.route('/admin/fichiers/<int:prop_id>')
def admin_fichiers(prop_id):
    if not session.get('admin'): return redirect(url_for('admin_login'))
    conn = get_db()
    p = conn.execute('SELECT nom FROM propositions WHERE id=?', (prop_id,)).fetchone()
    fichiers = conn.execute('SELECT * FROM fichiers WHERE proposition_id=?', (prop_id,)).fetchall()
    conn.close()
    return render_template("fichiers.html", fichiers=fichiers,
                                  title=f"Fichiers proposition #{prop_id} - {p['nom'] if p else ''}")

@app.route('/admin/fichiers-logement/<int:log_id>')
def admin_fichiers_logement(log_id):
    if not session.get('admin'): return redirect(url_for('admin_login'))
    conn = get_db()
    l = conn.execute('SELECT titre FROM logements WHERE id=?', (log_id,)).fetchone()
    fichiers = conn.execute('SELECT * FROM logement_photos WHERE logement_id=?', (log_id,)).fetchall()
    conn.close()
    return render_template("fichiers.html", fichiers=fichiers,
                                  title=f"Photos logement #{log_id} - {l['titre'] if l else ''}")

# --- DEMARRAGE -------------------------------------------------------------------

if __name__ == '__main__':
    _safe_makedirs(Config.UPLOAD_FOLDER)
    init_db()
    print("=" * 52)
    print("  Loge Facile Niger - Serveur demarre")
    print("  Site  : http://localhost:5000")
    print("  Admin : http://localhost:5000/admin")
    print("=" * 52)
    app.run(debug=True, host='0.0.0.0', port=5000)
