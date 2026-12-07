from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired,Email,Length,EqualTo
class RegisterForm(FlaskForm):
    email=StringField('Email',validators=[InputRequired(),Email(),Length(max=150)])
    password=PasswordField('Password',validators=[InputRequired(),Length(min=8,max=128)])
    confirm=PasswordField('Confirm password',validators=[InputRequired(),EqualTo('password',message='Passwords must match.')])
    submit=SubmitField('Create account')
class LoginForm(FlaskForm):
    email=StringField('Email',validators=[InputRequired(),Email(),Length(max=150)])
    password=PasswordField('Password',validators=[InputRequired(),Length(max=128)])
    submit=SubmitField('Sign in')
