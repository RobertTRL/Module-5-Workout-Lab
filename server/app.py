from flask import Flask, jsonify, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from models import *
from datetime import date

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

migrate = Migrate(app, db)

db.init_app(app)

# Define Routes here
"""
GET /workouts -> List all workouts

GET /workouts/<id> -> Stretch goal: include reps/sets/duration data from WorkoutExercises
                   -> Show a single workout with its associated exercises

POST /workouts -> Create a workout

DELETE /workouts/<id> -> Stretch goal: delete associated WorkoutExercises
                      -> Delete a workout

GET /exercises -> List all exercises

GET /exercises/<id> -> Show an exercise and associated workouts

POST /exercises -> Create an exercise

DELETE /exercises/<id> -> Stretch goal: delete associated WorkoutExercises
                       -> Delete an exercise

POST /workouts/<workout_id>/exercises/<exercise_id>/workout_exercises -> Add an exercise to a workout, including reps/sets/duration
"""

@app.route("/workouts", methods=["GET"])
def get_workouts():
    workouts = Workout.query.all()
    return jsonify(WorkoutSchema().dump(workouts, many=True)), 200

@app.route("/workouts/<int:id>", methods=["GET"])
def get_workout_by_id(id):
    workout = db.session.get(Workout, id)

    if not workout:
        return jsonify({"error": f"Workout with id {id} not found"}), 404

    return jsonify(WorkoutSchema().dump(workout)), 200

@app.route("/workouts", methods=["POST"])
def create_workout():
    json_data = request.get_json()

    if not json_data:
        return jsonify({"errors": "No data provided"}), 400

    try:
        data = WorkoutSchema().load(json_data)

    except ValidationError as err:
        return jsonify({"error_description": err.messages}), 400

    try:
        new_workout = Workout(
            date=data.get("date", date.today()),
            duration_minutes=data["duration_minutes"],
            notes=data.get("notes"),
        )

    except ValueError as err:
        return jsonify({"errors": str(err)}), 400

    db.session.add(new_workout)
    db.session.commit()

    return jsonify(WorkoutSchema().dump(new_workout)), 201

@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    workout = db.session.get(Workout, id)

    if not workout:
        return jsonify({"error": f"Workout with id {id} not found"}), 404

    db.session.delete(workout)
    db.session.commit()

    return jsonify(WorkoutSchema().dump(workout)), 200

@app.route("/exercises", methods=["GET"])
def get_exercises():
    exercises = Exercise.query.all()
    return jsonify(ExerciseSchema().dump(exercises, many=True)), 200

@app.route("/exercises/<int:id>", methods=["GET"])
def get_exercise_by_id(id):
    exercise = db.session.get(Exercise, id)

    if not exercise:
        return jsonify({"error": f"Exercise with id {id} not found"}), 404

    return jsonify(ExerciseSchema().dump(exercise)), 200

@app.route("/exercises", methods=["POST"])
def create_exercise():
    json_data = request.get_json()

    if not json_data:
        return jsonify({"errors": "No data provided"}), 400

    try:
        data = ExerciseSchema().load(json_data)

    except ValidationError as err:
        return jsonify({"error_description": err.messages}), 400

    try:
        new_exercise = Exercise(
            name=data["name"],
            category=data.get("category"),
            equipment_needed=data.get("equipment_needed", True),
        )

    except ValueError as err:
        return jsonify({"errors": str(err)}), 400

    db.session.add(new_exercise)
    db.session.commit()

    return jsonify(ExerciseSchema().dump(new_exercise)), 201

@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercises(id):
    exercise = db.session.get(Exercise, id)

    if not exercise:
        return jsonify({"error": f"Exercise with id {id} not found"}), 404

    db.session.delete(exercise)
    db.session.commit()

    return jsonify(ExerciseSchema().dump(exercise)), 200

@app.route("/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises", methods=["POST"])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.session.get(Workout, workout_id)
    exercise = db.session.get(Exercise, exercise_id)

    if not workout or not exercise:
        return jsonify({"errors": "Workout or Exercise not found"}), 404

    json_data = request.get_json()

    try:
        data = WorkoutExerciseSchema(exclude=("workout", "exercise")).load(json_data)

    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    try:
        we = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            reps=data["reps"],
            sets=data["sets"],
            duration_seconds=data.get("duration_seconds"),
        )
    except ValueError as err:
        return jsonify({"errors": str(err)}), 400

    db.session.add(we)
    db.session.commit()
    return jsonify(WorkoutExerciseSchema().dump(we)), 201

if __name__ == '__main__':
    app.run(port=5555, debug=True)