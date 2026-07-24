# Workout Tracker API

A simple Flask + SQLAlchemy REST API for tracking workouts, exercises, and the sets/reps performed for each exercise within a workout.

## Schema

![Database Schema](./Schema.png)

- **Exercise** – `id`, `name`, `category`, `equipment_needed`
- **Workout** – `id`, `date`, `duration_minutes`, `notes`
- **WorkoutExercise** (join table) – `id`, `workout_id`, `exercise_id`, `reps`, `sets`, `duration_seconds`

A `Workout` and `Exercise` have a many-to-many relationship through `WorkoutExercise`, which also stores the reps/sets/duration specific to that pairing.

## Setup

```bash
pipenv install
pipenv shell
flask db upgrade
python seed.py
python app.py
```

The API runs at `http://localhost:5555`.

## Routes

| Method | Route                                                              | Description                              |
|--------|---------------------------------------------------------------------|-------------------------------------------|
| GET    | `/workouts`                                                        | List all workouts                        |
| GET    | `/workouts/<id>`                                                   | Get a single workout                     |
| POST   | `/workouts`                                                        | Create a workout                         |
| DELETE | `/workouts/<id>`                                                   | Delete a workout                         |
| GET    | `/exercises`                                                       | List all exercises                       |
| GET    | `/exercises/<id>`                                                  | Get a single exercise                    |
| POST   | `/exercises`                                                       | Create an exercise                       |
| DELETE | `/exercises/<id>`                                                  | Delete an exercise                       |
| POST   | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout with reps/sets/duration |

## Tech Stack

- Flask
- Flask-SQLAlchemy / Flask-Migrate
- Marshmallow (validation/serialization)
- SQLite