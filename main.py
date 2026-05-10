from flask import Flask, render_template, request, jsonify, redirect
from models import db, Link
import random
import string
from urllib.parse import urlparse

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///links.db'
db.init_app(app)

def url_valida(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False

def gerar_link_curto():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=6))

@app.route('/shorten', methods=['POST'])
def index():
    print("Recebendo solicitação POST para encurtar link")
    link = request.args.get('link')

    # Verificar se o link é válido
    if not link or not url_valida(link):
        print("URL inválida recebida:", link)
        return jsonify({'error': 'URL inválida'}), 400
    
    # Verificar se o link já foi encurtado
    if Link.query.filter_by(link_original=link).first():
        print("URL já encurtada:", link)
        return jsonify({'link_encurtado': Link.query.filter_by(link_original=link).first().link_encurtado})

    # Gerar um link curto único
    link_encurtado = gerar_link_curto()
    while Link.query.filter_by(link_encurtado=link_encurtado).first():
        link_encurtado = gerar_link_curto()

    new_link = Link(link_original=link, link_encurtado=link_encurtado)
    
    # Salvar o link no banco de dados
    print("Salvando novo link:", new_link.link_original, "->", new_link.link_encurtado)
    try:
        db.session.add(new_link)
        db.session.commit()
        return jsonify({'link_encurtado': link_encurtado})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/<link_encurtado>')
def redirecionar(link_encurtado):
    print("Recebendo solicitação GET para redirecionar link curto:", link_encurtado)
    link = Link.query.filter_by(link_encurtado=link_encurtado).first()
    if link:
        print("Redirecionando para URL original:", link.link_original)
        return redirect(link.link_original)
    else:
        print("Link curto não encontrado:", link_encurtado)
        return jsonify({'error': 'Link curto não encontrado'}), 404

@app.route('/', methods=['GET', 'POST'])
def home():
    return render_template('home.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)