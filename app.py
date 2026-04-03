from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

#  pour la production :
port = int(os.environ.get("PORT", 5000))
debug = os.environ.get("DEBUG", "False") == "True"

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-12345')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///voitures.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modèles
class Voiture(db.Model):
    __tablename__ = 'voitures'
    
    id = db.Column(db.Integer, primary_key=True)
    marque = db.Column(db.String(100), nullable=False)
    modele = db.Column(db.String(100), nullable=False)
    annee = db.Column(db.Integer, nullable=False)
    prix = db.Column(db.Float, nullable=False)
    carburant = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(200))
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Voiture {self.marque} {self.modele}>'

class Suggestion(db.Model):
    __tablename__ = 'suggestions'
    
    id = db.Column(db.Integer, primary_key=True)
    nom_visiteur = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    marque = db.Column(db.String(100), nullable=False)
    modele = db.Column(db.String(100), nullable=False)
    commentaire = db.Column(db.Text)
    date_suggestion = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='en_attente')
    
    def __repr__(self):
        return f'<Suggestion {self.marque} {self.modele}>'

# Routes
@app.route('/')
def index():
    voitures = Voiture.query.order_by(Voiture.date_ajout.desc()).limit(6).all()
    return render_template('index.html', voitures=voitures)

@app.route('/voitures')
def voitures():
    marque = request.args.get('marque', '')
    if marque:
        voitures_list = Voiture.query.filter(Voiture.marque.ilike(f'%{marque}%')).all()
    else:
        voitures_list = Voiture.query.all()
    return render_template('voitures.html', voitures=voitures_list)

@app.route('/voiture/<int:id>')
def voiture_detail(id):
    voiture = Voiture.query.get_or_404(id)
    return render_template('voiture_detail.html', voiture=voiture)

@app.route('/suggestion', methods=['GET', 'POST'])
def suggestion():
    if request.method == 'POST':
        suggestion = Suggestion(
            nom_visiteur=request.form['nom'],
            email=request.form['email'],
            marque=request.form['marque'],
            modele=request.form['modele'],
            commentaire=request.form.get('commentaire', '')
        )
        db.session.add(suggestion)
        db.session.commit()
        flash('Merci pour votre suggestion ! Elle sera examinée par notre équipe.', 'success')
        return redirect(url_for('index'))
    
    return render_template('suggestion.html')

@app.route('/admin')
def admin():
    suggestions = Suggestion.query.order_by(Suggestion.date_suggestion.desc()).all()
    voitures = Voiture.query.all()
    return render_template('admin.html', suggestions=suggestions, voitures=voitures)

@app.route('/admin/approuver/<int:id>')
def approuver_suggestion(id):
    suggestion = Suggestion.query.get_or_404(id)
    
    voiture = Voiture(
        marque=suggestion.marque,
        modele=suggestion.modele,
        annee=2024,
        prix=0,
        carburant='Essence',
        description=suggestion.commentaire
    )
    
    db.session.add(voiture)
    suggestion.statut = 'approuve'
    db.session.commit()
    
    flash(f'La suggestion pour {suggestion.marque} {suggestion.modele} a été approuvée.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/rejeter/<int:id>')
def rejeter_suggestion(id):
    suggestion = Suggestion.query.get_or_404(id)
    suggestion.statut = 'rejete'
    db.session.commit()
    
    flash(f'La suggestion pour {suggestion.marque} {suggestion.modele} a été rejetée.', 'warning')
    return redirect(url_for('admin'))

@app.route('/admin/supprimer_voiture/<int:id>')
def supprimer_voiture(id):
    voiture = Voiture.query.get_or_404(id)
    db.session.delete(voiture)
    db.session.commit()
    
    flash(f'La voiture {voiture.marque} {voiture.modele} a été supprimée.', 'danger')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=port, debug=debug)