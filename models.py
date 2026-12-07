from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
# Retain the Activity 10 database schema for account compatibility.
db=SQLAlchemy()
class User(UserMixin,db.Model):
    __tablename__='users'
    id=db.Column(db.Integer,primary_key=True)
    email=db.Column(db.String(150),unique=True,nullable=False)
    password=db.Column(db.String(256),nullable=False)
class Student(db.Model):
    __tablename__='students'
    id=db.Column(db.Integer,primary_key=True)
    full_name=db.Column(db.String(150),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False)
