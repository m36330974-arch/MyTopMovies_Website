from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, SubmitField, validators , FloatField , IntegerField
from wtforms.validators import DataRequired
import requests , os

app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)

class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)

class Movies(db.Model):
    id: Mapped[int] = mapped_column(Integer , primary_key=True)
    title: Mapped[str] = mapped_column(String(100) , nullable=False)
    year: Mapped[int] = mapped_column(Integer , nullable=False)
    description: Mapped[str] = mapped_column(String(250) , nullable=False , unique=True)
    review: Mapped[str] = mapped_column(String(200) , nullable=False)
    ranking: Mapped[int] = mapped_column(Integer , nullable=False )
    rating: Mapped[str|float] = mapped_column(Integer , nullable=False)
    img_url: Mapped[str] = mapped_column(String , nullable=False)

with app.app_context():
    db.create_all()

class MovieForm(FlaskForm):
    title = StringField("Movie's Name", validators=[DataRequired()])
    add = SubmitField("Add Movie")

class RatingForm(FlaskForm):
    review = StringField("Movie's Review", validators=[DataRequired()])
    rating = FloatField("Rating for the Movie" , validators=[DataRequired()])
    submit = SubmitField("Submit")

@app.route("/")
def home():
    all_movies = db.session.execute(db.select(Movies)).scalars().all()
    return render_template("index.html",all_movies=all_movies)

@app.route("/add", methods=["GET","POST"])
def add_movie():
    movie_form = MovieForm()
    movie_url = "https://www.omdbapi.com/"
    if movie_form.validate_on_submit():
        params = {
            "apiKey": os.environ.get("OMDB_KEY"),
            "t": request.form.get("title")
        }
        response = requests.get(movie_url, params=params)
        response.raise_for_status()
        dict_info = response.json()
        new_movie = Movies(title=dict_info["Title"] , year=dict_info["Year"] , review="Is a Must Watch Flim" , description=dict_info["Plot"],
                           img_url=dict_info["Poster"], rating=dict_info["imdbRating"] , ranking=1)
        db.session.add(new_movie)
        db.session.commit()
        return redirect(url_for("home"))

    return render_template("add.html",form=movie_form)

@app.route('/edit/<int:movie_id>' , methods=["GET","POST"])
def edit_movie(movie_id):
    rate_form = RatingForm()
    if request.method == "POST":
        movie = db.get_or_404(Movies , movie_id)
        if rate_form.validate_on_submit():
            movie.rating = rate_form.rating.data
            movie.review = rate_form.review.data
            db.session.commit()
            return redirect(url_for("home"))

    return render_template("edit.html", form=rate_form)

@app.route("/delete/<int:movie_id>", methods=["GET","POST"])
def delete_movie(movie_id):
    movie = db.get_or_404(Movies , movie_id)
    db.session.delete(movie)
    db.session.commit()
    return redirect(url_for("home"))

if __name__ == '__main__':
    app.run(debug=True , use_reloader=False)
