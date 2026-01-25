from flask import Flask, redirect, render_template, request, jsonify

from flask_sqlalchemy import SQLAlchemy


# flask, db init
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///one_note.db'
db = SQLAlchemy(app)


# note db model
class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)


    def to_dict(self):
        return{
            "id": self.id,
            "content": self.content
        }

    def __repr__(self) -> str:
        return f"Note {self.id}"

with app.app_context():
    db.create_all()


@app.route("/")
def root():
    return "Hello world"

# POST new note API
@app.route("/api/notes", methods=["POST"])
def api_create_note():
    data = request.get_json()

    if not data:
        return jsonify({"message": "no request data"}), 400
    
    content = data.get('content')
    if not content:
        return jsonify({"message": "field 'content' is required"}), 400
    
    if not isinstance(content, str):
        return jsonify({"message": "'content' field must be of type string"}), 400
    
    note = Note(content=content)

    try:
        db.session.add(note)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": e})
    
    return jsonify({"message": "Note added successfully"}), 201


# GET all notes API
@app.route("/api/notes", methods=["GET"])
def api_get_all_notes() -> dict:
    notes = Note.query.all()

    return jsonify({
        "all_notes": [note.to_dict() for note in notes]
    })



# GET note by ID
@app.route("/api/notes/<int:id>")
def api_get_note_by_id(id):
    note = Note.query.get_or_404(id)

    return jsonify(note.to_dict())


# DELETE note by ID
@app.route("/api/notes/delete/<int:id>", methods=["DELETE"])
def api_delete_note_by_id(id):
    note_to_delete = Note.query.get_or_404(id)

    try:
        db.session.delete(note_to_delete)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": e})
        
    return jsonify({"message": "note successfully deleted"})


# PUT note by Id (update)

@app.route("/api/notes/update/<int:id>", methods=["PUT"])
def api_update_note_by_id(id):
    note_to_update = Note.query.get_or_404(id)

    data = request.get_json(id)

    note_to_update.content = data['content']
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": e})
    
    return jsonify({"message": f"note with Id: {note_to_update.id} updated succesfully"})



# TODO - Replace note functionality

# TODO - Timer for note functionality

# TODO - 

if __name__ == "__main__":
    app.run(debug=True)