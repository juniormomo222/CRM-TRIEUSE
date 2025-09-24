from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from sqlalchemy import event
from sqlalchemy.engine import Engine

# ======================
# 🔧 CONFIGURATION
# ======================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'crm_trieuses_2024_secure_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crm_trieuses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ======================
# 🔹 ACTIVER FOREIGN KEYS SQLITE
# ======================
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

# ======================
# 📊 TABLES
# ======================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Trieuse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    matricule = db.Column(db.String(20), unique=True, nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    absences = db.Column(db.Text, default="")
    conges = db.Column(db.Text, default="")

class Operation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trieuse_id = db.Column(db.Integer, db.ForeignKey('trieuse.id', ondelete='CASCADE'), nullable=False)
    type_billet = db.Column(db.String(20), nullable=False)
    type_tri = db.Column(db.String(50), nullable=False)
    nb_billets = db.Column(db.Integer, nullable=False)
    prime = db.Column(db.Float, nullable=False)
    date_operation = db.Column(db.Date, nullable=False)
    date_saisie = db.Column(db.DateTime, default=datetime.utcnow)

    trieuse = db.relationship('Trieuse', backref=db.backref('operations', cascade="all, delete-orphan"))

# ======================
# 🔄 INIT DB
# ======================
with app.app_context():
    db.create_all()
   
# ======================
# 🔐 AUTH
# ======================
@app.route('/')
def home():
    return redirect(url_for('dashboard') if 'user_id' in session else url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            flash("Connexion réussie ✅", "success")
            return redirect(url_for('dashboard'))
        flash("❌ Identifiants incorrects", "error")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash("❌ Nom d'utilisateur déjà pris", "error")
        else:
            new_user = User(username=request.form['username'],
                            password=generate_password_hash(request.form['password']))
            db.session.add(new_user)
            db.session.commit()
            flash("✅ Utilisateur créé avec succès !", "success")
            return redirect(url_for('login'))
    return render_template('register.html')

# ======================
# 🏠 DASHBOARD
# ======================
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'])

# ======================
# 👥 CRUD TRIEUSES
# ======================
@app.route('/trieuses')
def trieuses():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('trieuses.html', trieuses=Trieuse.query.all())

@app.route('/trieuses/add', methods=['POST'])
def trieuse_add():
    tr = Trieuse(matricule=request.form['matricule'], nom=request.form['nom'])
    db.session.add(tr)
    db.session.commit()
    flash("✅ Trieuse ajoutée", "success")
    return redirect(url_for('trieuses'))

@app.route('/trieuses/edit/<int:id>', methods=['GET', 'POST'])
def trieuse_edit(id):
    tr = Trieuse.query.get_or_404(id)
    if request.method == 'POST':
        new_matricule = request.form['matricule']
        # Vérification unicité
        if Trieuse.query.filter(Trieuse.matricule == new_matricule, Trieuse.id != tr.id).first():
            flash("❌ Ce matricule existe déjà", "error")
            return redirect(url_for('trieuse_edit', id=tr.id))
        tr.matricule = new_matricule
        tr.nom = request.form['nom']
        db.session.commit()
        flash("✅ Trieuse modifiée", "success")
        return redirect(url_for('trieuses'))
    return render_template('trieuse_edit.html', trieuse=tr)

@app.route('/trieuses/absences/<int:id>', methods=['GET', 'POST'])
def trieuse_absences(id):
    tr = Trieuse.query.get_or_404(id)
    if request.method == 'POST':
        tr.absences = request.form.get('absences', '')
        tr.conges = request.form.get('conges', '')
        db.session.commit()
        flash("✅ Absences et congés mis à jour", "success")
        return redirect(url_for('trieuses'))
    return render_template('trieuse_absences.html', trieuse=tr)

@app.route('/trieuses/delete/<int:id>')
def trieuse_delete(id):
    tr = Trieuse.query.get_or_404(id)
    db.session.delete(tr)
    db.session.commit()
    flash("🗑️ Trieuse supprimée", "success")
    return redirect(url_for('trieuses'))

# ======================
# 📝 OPERATIONS
# ======================
BILLETS = ["500", "1000", "2000", "5000", "10000"]
TRIS = ["Tri Manuel", "Tri Mécanique", "Tri de Contrôle"]

@app.route('/operations')
def operations():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('operations.html',
                           operations=Operation.query.all(),
                           trieuses=Trieuse.query.all(),
                           BILLETS=BILLETS, TRIS=TRIS)

@app.route('/operations/add', methods=['POST'])
def operation_add():
    op = Operation(
        trieuse_id=request.form['trieuse_id'],
        type_billet=request.form['type_billet'],
        type_tri=request.form['type_tri'],
        nb_billets=int(request.form['nb_billets']),
        prime=float(request.form['prime']),
        date_operation=datetime.strptime(request.form['date_operation'], "%Y-%m-%d").date()
    )
    db.session.add(op)
    db.session.commit()
    flash("✅ Opération ajoutée", "success")
    return redirect(url_for('operations'))

@app.route('/operations/edit/<int:id>', methods=['GET', 'POST'])
def operation_edit(id):
    op = Operation.query.get_or_404(id)
    if request.method == 'POST':
        op.trieuse_id = request.form['trieuse_id']
        op.type_billet = request.form['type_billet']
        op.type_tri = request.form['type_tri']
        op.nb_billets = int(request.form['nb_billets'])
        op.prime = float(request.form['prime'])
        op.date_operation = datetime.strptime(request.form['date_operation'], "%Y-%m-%d").date()
        db.session.commit()
        flash(f"✅ Opération #{op.id} modifiée", "success")
        return redirect(url_for('operations'))
    return render_template('operation_edit.html', operation=op, trieuses=Trieuse.query.all(), BILLETS=BILLETS, TRIS=TRIS)

@app.route('/operations/delete/<int:id>')
def operation_delete(id):
    op = Operation.query.get_or_404(id)
    db.session.delete(op)
    db.session.commit()
    flash(f"🗑️ Opération #{op.id} supprimée", "success")
    return redirect(url_for('operations'))

# ======================
# 📊 CONSULTATION
# ======================
@app.route('/consultation')
def consultation():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    search_nom = request.args.get("nom")
    search_id = request.args.get("id")
    query = Trieuse.query
    if search_nom:
        query = query.filter(Trieuse.nom.contains(search_nom))
    if search_id:
        query = query.filter(Trieuse.matricule.contains(search_id))
    trieuses = query.all()
    return render_template('consultation.html', trieuses=trieuses)

# ======================
# 🚀 LANCEMENT
# ======================
if __name__ == '__main__':
    print("🎯 Serveur lancé : http://127.0.0.1:5000/")
    app.run(debug=True, port=5000)
