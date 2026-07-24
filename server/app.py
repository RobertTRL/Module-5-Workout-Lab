from flask import Flask, make_response, jsonify
from flask_migrate import Migrate

from models import *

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
    return jsonify(WorkoutSchema.dump(workouts, many=True)), 200

@app.route("/workouts/<id>", methods=["GET"])
def get_workout_by_id(id):
    workout = db.session.get(Workout, id)

    if not workout:
        return jsonify({"error": f"Workout with id {id} not found"}), 404

    return jsonify(WorkoutSchema.dump(workout)), 200

if __name__ == '__main__':
    app.run(port=5555, debug=True)