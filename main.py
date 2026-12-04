from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# ---------- 1. SETUP ----------
app = Flask(__name__)                                         # create the app
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///travel.db" # database file
db = SQLAlchemy(app)                                          # connect app to database


# ---------- 2. MODEL (a table in the database) ----------
class Destination(db.Model):
    id = db.Column(db.Integer, primary_key=True)              # unique number, auto-generated
    destination = db.Column(db.String(50), nullable=False)    # nullable=False -> required
    country = db.Column(db.String(50), nullable=False)
    rating = db.Column(db.Float, nullable=False)

    # Converts a database row into a dictionary, so jsonify can send it as JSON
    def to_dict(self):
        return {
            "id": self.id,
            "destination": self.destination,
            "country": self.country,
            "rating": self.rating,
        }


# ---------- 3. ROUTES ----------

# HOME
@app.route("/")
def home():
    return jsonify({"message": "Welcome to the Travel API"})


# GET (all) -> read every destination
@app.route("/destinations", methods=["GET"])
def get_destinations():
    destinations = Destination.query.all()                    # SELECT * FROM destination
    return jsonify([d.to_dict() for d in destinations])       # list of dictionaries -> JSON


# GET (one) -> read a single destination by id
@app.route("/destinations/<int:destination_id>", methods=["GET"])
def get_destination(destination_id):                          # <int:...> in the URL becomes this variable
    destination = db.session.get(Destination, destination_id)
    if destination:
        return jsonify(destination.to_dict())
    return jsonify({"error": "Destination not found!"}), 404


# POST -> create a new destination
@app.route("/destinations", methods=["POST"])
def add_destination():
    data = request.get_json()                                 # read the JSON the client sent

    new_destination = Destination(
        destination=data["destination"],
        country=data["country"],
        rating=data["rating"],
    )

    db.session.add(new_destination)                           # stage the new row
    db.session.commit()                                       # save it to the database

    return jsonify(new_destination.to_dict()), 201            # 201 = "Created"


# PUT -> update an existing destination
@app.route("/destinations/<int:destination_id>", methods=["PUT"])
def update_destination(destination_id):
    data = request.get_json()
    destination = db.session.get(Destination, destination_id) # find the row first

    if destination:
        # data.get("x", old_value) -> use the new value, or keep the old one if not sent
        destination.destination = data.get("destination", destination.destination)
        destination.country = data.get("country", destination.country)
        destination.rating = data.get("rating", destination.rating)

        db.session.commit()                                   # save changes
        return jsonify(destination.to_dict())
    return jsonify({"error": "Destination not found!"}), 404


# DELETE -> remove a destination
@app.route("/destinations/<int:destination_id>", methods=["DELETE"])
def delete_destination(destination_id):
    destination = db.session.get(Destination, destination_id)

    if destination:
        db.session.delete(destination)
        db.session.commit()
        return jsonify({"message": "Destination was deleted!"})
    return jsonify({"error": "Destination not found!"}), 404


# ---------- 4. RUN ----------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()                                       # create the table if it doesn't exist
    app.run(debug=True)                                       # debug=True auto-reloads on save