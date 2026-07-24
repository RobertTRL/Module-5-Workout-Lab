from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from sqlalchemy import MetaData
from sqlalchemy.sql import func
from sqlalchemy.ext.associationproxy import association_proxy
from marshmallow import Schema, fields, validate
from datetime import date

db = SQLAlchemy(metadata=MetaData())

# Define Models here
"""
Exercise 
        -> id (integer, primary key)
        -> name (string)
        -> category (string)
        -> equipment_needed (boolean)

Workout  
        -> id (integer, primary key)
        -> date (date)
        -> duration_minutes (integer)
        -> notes (text)

WorkoutExercises (Join Table)
        -> id (primary key)
        -> workout_id (foreign key to Workout)
        -> exercise_id (foreign key to Exercise)
        -> reps (integer)
        -> sets (integer)
        -> duration_seconds (integer)

"""

class Exercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    category = db.Column(db.String)
    equipment_needed = db.Column(db.Boolean, default=True)

    workoutexercises = db.relationship("WorkoutExercise", back_populates="exercise", cascade="all, delete-orphan")

    workouts = association_proxy("workoutexercises", "workout")

    @validates("name")
    def validate_name(self, key, name):
        if name is None:
            raise ValueError("You cannot enter None as a value")

        if not name.strip():
            raise ValueError("You cannot enter an empty string or whitespace chars only")

        return name

class ExerciseSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True)
    category = fields.String(required=False)
    equipment_needed = fields.Bool(required=False)

    workoutexercises = fields.List(fields.Nested(lambda: WorkoutExerciseSchema, exclude=("exercise",)), dump_only=True)
        
class Workout(db.Model):
    __tablename__ = 'workouts'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, server_default=func.current_date())
    duration_minutes = db.Column(db.Integer, db.CheckConstraint("duration_minutes > 0"), nullable=False)
    notes = db.Column(db.String(250))

    workoutexercises = db.relationship("WorkoutExercise", back_populates="workout", cascade="all, delete-orphan")

    exercises = association_proxy("workoutexercises", "exercise")

    @validates("date")
    def validate_date(self, key, dateArg):
        if dateArg and not isinstance(dateArg, date):
            raise ValueError("Your date is not a valid date object")
        
        if dateArg and dateArg < date.today():
            raise ValueError("Your date cannot be in the past")

        return dateArg

    @validates("duration_minutes")
    def validate_duration_minutes(self, key, duration_minutes):
        if duration_minutes <= 0:
            raise ValueError("You cannot enter a negative duration")

        return duration_minutes

    @validates("notes")
    def validate_notes(self, key, notes):
        if notes and len(notes) > 250:
            raise ValueError("Your notes cannot be more than 250 chars long")

        return notes

class WorkoutSchema(Schema):
    id = fields.Integer(dump_only=True)
    date = fields.Date(required=False)
    duration_minutes = fields.Integer(required=True)
    notes = fields.String(required=False, validate=validate.Length(max=250))

    workoutexercises = fields.List(fields.Nested(lambda :WorkoutExerciseSchema, exclude=("workout",)), dump_only=True)
        
class WorkoutExercise(db.Model):
    __tablename__ = 'workoutexercises'

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    reps = db.Column(db.Integer, db.CheckConstraint("reps > 0"), nullable=False)
    sets = db.Column(db.Integer, db.CheckConstraint("sets > 0"), nullable=False)
    duration_seconds = db.Column(db.Integer, db.CheckConstraint("duration_seconds > 0"))

    exercise = db.relationship("Exercise", back_populates="workoutexercises")

    workout = db.relationship("Workout", back_populates="workoutexercises")

    @validates("reps", "sets", "duration_seconds")
    def positive_num_validator(self, key, value):
        if value is None:
            if key in ("reps", "sets"):
                raise ValueError(f"{key} is required")
            return value
    
        if value < 0:
            raise ValueError(f"Your {key} value cannot be negative")

        return value

class WorkoutExerciseSchema(Schema):
    id = fields.Integer(dump_only=True)
    reps = fields.Int(required=True, validate=validate.Range(min=1))
    sets = fields.Int(required=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(required=False, validate=validate.Range(min=1))

    exercise = fields.Nested(lambda: ExerciseSchema(exclude=("workoutexercises",)))
    workout = fields.Nested(lambda: WorkoutSchema(exclude=("workoutexercises",)))
