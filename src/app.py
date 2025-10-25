"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, Favorite
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/user', methods=['GET'])
def handle_hello():

    response_body = {
        "msg": "Hello, this is your GET /user response "
    }

    return jsonify(response_body), 200



@app.route('/people', methods=['GET'])
def get_all_people():
    # Obtener todos los personajes de la base de datos
    all_people = People.query.all()
    
    # Serializar los resultados
    results = [person.serialize() for person in all_people]
    
    return jsonify(results), 200


@app.route('/people/<int:people_id>', methods=['GET'])
def get_one_person(people_id):
    # Buscar el personaje por ID
    person = People.query.get(people_id)
    
    # Si no existe, devolver error 404
    if person is None:
        return jsonify({"msg": "Personaje no encontrado"}), 404
    
    return jsonify(person.serialize()), 200

@app.route('/planets', methods=['GET'])
def get_all_planets():
    # Obtener todos los planetas de la base de datos
    all_planets = Planet.query.all()
    
    # Serializar los resultados
    results = [planet.serialize() for planet in all_planets]
    
    return jsonify(results), 200


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_one_planet(planet_id):
    # Buscar el planeta por ID
    planet = Planet.query.get(planet_id)
    
    # Si no existe, devolver error 404
    if planet is None:
        return jsonify({"msg": "Planeta no encontrado"}), 404
    
    return jsonify(planet.serialize()), 200
# this only runs if `$ python src/app.py` is executed

@app.route('/users', methods=['GET'])
def get_all_users():
    # Obtener todos los usuarios
    all_users = User.query.all()
    
    # Serializar los resultados
    results = [user.serialize() for user in all_users]
    
    return jsonify(results), 200


@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    # Por ahora usaremos el usuario con ID 1 (el primero)
    # En un proyecto real, esto vendría del sistema de autenticación
    user_id = 2
    
    # Obtener todos los favoritos del usuario
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    
    # Serializar los resultados
    results = [favorite.serialize() for favorite in favorites]
    
    return jsonify(results), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    # Usuario actual (en un proyecto real vendría de la autenticación)
    user_id = 2
    
    # Verificar que el planeta existe
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({"msg": "Planeta no encontrado"}), 404
    
    # Verificar que no esté ya en favoritos
    existing_favorite = Favorite.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    if existing_favorite:
        return jsonify({"msg": "Este planeta ya está en favoritos"}), 400
    
    # Crear el nuevo favorito
    new_favorite = Favorite(user_id=user_id, planet_id=planet_id)
    db.session.add(new_favorite)
    db.session.commit()
    
    return jsonify({"msg": "Planeta agregado a favoritos"}), 201


@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    # Usuario actual (en un proyecto real vendría de la autenticación)
    user_id = 2
    
    # Verificar que el personaje existe
    person = People.query.get(people_id)
    if person is None:
        return jsonify({"msg": "Personaje no encontrado"}), 404
    
    # Verificar que no esté ya en favoritos
    existing_favorite = Favorite.query.filter_by(user_id=user_id, people_id=people_id).first()
    if existing_favorite:
        return jsonify({"msg": "Este personaje ya está en favoritos"}), 400
    
    # Crear el nuevo favorito
    new_favorite = Favorite(user_id=user_id, people_id=people_id)
    db.session.add(new_favorite)
    db.session.commit()
    
    return jsonify({"msg": "Personaje agregado a favoritos"}), 201


@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    # Usuario actual (en un proyecto real vendría de la autenticación)
    user_id = 2
    
    # Buscar el favorito
    favorite = Favorite.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    
    # Si no existe, devolver error
    if favorite is None:
        return jsonify({"msg": "Este planeta no está en favoritos"}), 404
    
    # Eliminar el favorito
    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({"msg": "Planeta eliminado de favoritos"}), 200


@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    # Usuario actual (en un proyecto real vendría de la autenticación)
    user_id = 2
    
    # Buscar el favorito
    favorite = Favorite.query.filter_by(user_id=user_id, people_id=people_id).first()
    
    # Si no existe, devolver error
    if favorite is None:
        return jsonify({"msg": "Este personaje no está en favoritos"}), 404
    
    # Eliminar el favorito
    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({"msg": "Personaje eliminado de favoritos"}), 200

    

@app.route('/people', methods=['POST'])
def create_person():
    # Obtener los datos del body del request
    body = request.get_json()
    
    # Validar que tenga el campo 'name' como mínimo
    if body is None or 'name' not in body:
        return jsonify({"msg": "El campo 'name' es requerido"}), 400
    
    # Crear el nuevo personaje
    new_person = People(
        name=body['name'],
        height=body.get('height', ''),
        mass=body.get('mass', ''),
        hair_color=body.get('hair_color', ''),
        eye_color=body.get('eye_color', '')
    )
    
    db.session.add(new_person)
    db.session.commit()
    
    return jsonify(new_person.serialize()), 201


@app.route('/planets', methods=['POST'])
def create_planet():
    # Obtener los datos del body del request
    body = request.get_json()
    
    # Validar que tenga el campo 'name' como mínimo
    if body is None or 'name' not in body:
        return jsonify({"msg": "El campo 'name' es requerido"}), 400
    
    # Crear el nuevo planeta
    new_planet = Planet(
        name=body['name'],
        diameter=body.get('diameter', ''),
        climate=body.get('climate', ''),
        population=body.get('population', ''),
        terrain=body.get('terrain', '')
    )
    
    db.session.add(new_planet)
    db.session.commit()
    
    return jsonify(new_planet.serialize()), 201

@app.route('/create-user', methods=['POST'])
def create_user():
    user = User(email="test@test.com", password="123456", is_active=True)
    db.session.add(user)
    db.session.commit()
    return jsonify(user.serialize()), 201

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
