from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from sqlalchemy import MetaData
from sqlalchemy.ext.associationproxy import association_proxy
from marshmallow import Schema, fields

db = SQLAlchemy(metadata=MetaData)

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