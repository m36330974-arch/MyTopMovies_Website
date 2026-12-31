from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, SubmitField
from wtforms.fields.numeric import FloatField
from wtforms.validators import DataRequired
import requests , json
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_KEY')
Bootstrap5(app)
csrf = CSRFProtect(app)
api_key = os.getenv('MOVIES_API')


class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('MOVIES_SQL_KEY')
db = SQLAlchemy(model_class=Base)
db.init_app(app)
class TopMovies(db.Model):
    id : Mapped[int] = mapped_column(Integer , primary_key=True)
    title : Mapped[str] = mapped_column(String(100) , nullable=False , unique=True)
    year : Mapped[int] = mapped_column(Integer , nullable=False)
    description : Mapped[str] = mapped_column(String(150), nullable=False)
    review : Mapped[str] = mapped_column(String(100) , nullable=False)
    rating : Mapped[float] = mapped_column(Float , nullable=False)
    ranking : Mapped[int] = mapped_column(Integer , nullable=False , unique=True)
    img_url : Mapped[str] = mapped_column(String(300) , nullable=False)

# with app.app_context():
#     db.create_all()

all_titles = ["Inception","Dhurandhar 2","The Dark Knight","Rang De Basanti","Phir Hera Pheri","Kal Ho Naa Ho","3 Idiots","Interstellar"
              ,"Baahubali 2","Krantiveer"]
all_years = [2010 , 2026 , 2008 , 2005 , 2004 , 2003 , 2009 , 2014 , 2018 , 1994]
all_descriptions = ["Inception (2010) is a science fiction heist film written and directed by Christopher Nolan, starring Leonardo DiCaprio as a thief who infiltrates targets' dreams to steal secrets and is offered a chance to clear his name by planting an idea instead. It released in U.S. and U.K. theaters on July 16, 2010 (following a July 8 London premiere), grossed $839 million worldwide, and won four Academy Awards",
                    " Amidst personal tragedy and a mission, Hamza deepens his intelligence work to dismantle Pakistan's criminal network.",
                    "The Dark Knight is a 2008 crime-thriller superhero film directed by Christopher Nolan, starring Christian Bale as Batman and Heath Ledger as the Joker. Released in the United States on July 18, 2008, it is the sequel to Batman Begins (2005) and the middle entry in The Dark Knight trilogy.",
                    "Rang De Basanti (2006)A popular Hindi drama film directed by Rakeysh Omprakash Mehra, it tells the story of a group of carefree college friends from Delhi who, instead of playing freedom fighters in a British filmmaker's documentary, take a stand against the system and corruption.The film's music was composed by A. R. Rahman and it received major recognition, including a National Film Award, a BAFTA nomination, and India's official entry for the Oscars",
                    "Phir Hera Pheri (2006)is a popular Hindi comedy film written and directed by Neeraj Vora, a sequel to the 2000 film Hera PheriMade at a budget of approximately ₹18 crore, the film grossed approximately ₹90 crore at the box office",
                    "Kal Ho Na Ho (2003)is a popular Hindi romantic comedy-drama film directed by Nikhil Advani and written by Karan Johar, starring Shah Rukh Khan, Preity Zinta and Saif Ali Khan in lead roles.It was produced by Yash Johar and Karan Johar under the banner of Dharma Productions",
                    "3 Idiots is a2009 Indian Hindi-language comedy-drama directed by Rajkumar Hirani and produced by Vidhu Vinod Chopra, following three engineering students who challenge a rigid education system while two of them search for their missing college friend years later.. Loosely adapted from Chetan Bhagat's novel Five Point Someone , the film ran for 171 minutes and became a massive box-office and critical hit upon its December 25, 2009 release",
                    "Interstellar isa 2014 sci-fi drama directed by Christopher Nolan about a team of astronauts who travel through a wormhole in search of a new home for humanity as crop blight and dust storms devastate Earth. Running 169 minutes, it was made on a $165 million budget and grossed $782.7 million worldwide",
                    "Baahubali 2: The Conclusion (2017)is an Indian epic action drama film directed by S.S. Rajamouli, which chronicles the story of the rivalry and betrayal between Amarendra Baahubali and Bhallaladeva.Made on a budget of approximately ₹250 crore, the film became a major success in Indian cinema, grossing over ₹1900 crore worldwide",
                    "Krantiveer (1994)It is a popular Hindi action-drama film directed by Mehul Kumar, starring Nana Patekar in the lead role of Pratap Narayan Tilak.The film was released on 22 July 1994 and became the third highest-grossing film of 1994 due to its strong dialogues and social message"]
all_ratings = [9.5 , 9.3 , 9.2 , 9.5 , 9.0 , 9.1 , 9 , 8.9 , 8.8 , 9.0]
# all_rankings = [1 , 2 , 3 , 4 , 5 , 6 , 7,  8 , 9 , 10]
all_urls = ["https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSHNeeR0apUAjeN32qqGAOWnUl6MHkOSvOL8KvZMdZPQA&s=10","https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSCXbWNPQX5r8b_qj8SX574QeoV5b8IwfVejZXN_KhfI_4tB1PY3dgkIgqM&s=10",
            "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS3IPG6Y0QglIjBJBHJRq14C0MSGFma8PxhgUcL-Q6MJQ&s","https://m.media-amazon.com/images/I/71TRjpEYdFL._AC_UF894,1000_QL80_.jpg",
            "https://m.media-amazon.com/images/S/pv-target-images/94e4e6e69edac08ca69ffce8a45d08464f8044f844433cebaeaf5cb9d3261937.jpg","https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQnohkJThqO3VBQuVQYX_bcpRfNhn0d7OOT-XO8ySg6q7Zfp9-34vdXAJgW&s=10",
            "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQAMnOs5MxDtiQQGWZ0r1bZEBCQS2xq09hPqvn1Kq6lsQ&s=10","https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcShNCiGRHC9t4dGuxrSu6UF8OsoBWWI2f6NESttzIyayfr8wVSug_cdKQY&s=10",
            "https://m.media-amazon.com/images/M/MV5BYjAwZWE2NmUtYjFjYy00Y2EyLTg4OTgtNmQ0NTQyY2M0NjE1XkEyXkFqcGc@._V1_.jpg","https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRsBfWhHsb3usIJAjTJ2r4LH10oILELBdPiuPvteqWAVxrlKpCMI3HuEQ5T&s=10"]

# with app.app_context():
#     for loop in range(0 , 10):
#          new_movie = TopMovies(title=all_titles[loop] , year= all_years[loop] ,description=all_descriptions[loop] , review="Great Movie is a Must Watch", rating=all_ratings[loop] , ranking=all_rankings[loop] , img_url=all_urls[loop])
#          db.session.add(new_movie)
#          db.session.commit()

class RateMovie(FlaskForm):
    rating = FloatField("Your New Rating" , validators=[DataRequired()])
    review = StringField("Your Review for the Movie" , validators=[DataRequired()])
    submit = SubmitField("Submit")

@app.route("/")
def home():
    with app.app_context():
        all_movies = db.session.execute(db.select(TopMovies)).scalars().all()

    return render_template("index.html" , all_movies=all_movies)


@app.route('/edit/<movie_id>' , methods=["GET","POST"])
def edit_page(movie_id):
    form = RateMovie()
    if request.method == "POST":
        if form.validate_on_submit():
            with app.app_context():
                update_record = db.session.execute(db.select(TopMovies).where(TopMovies.id==movie_id)).scalar()
                update_record.rating = form.rating.data
                update_record.review = form.review.data
                db.session.commit()
            return redirect(url_for("home"))

        return render_template("edit.html" , form = form)
    return render_template("edit.html", form=form)

@app.route('/add', methods=["GET","POST"])
def add_page():
    if request.method == "POST":
        params = {
            "apiKey": api_key,
            "t": f"{request.form["movie-name"]}"
        }
        response = requests.get(url="https://www.omdbapi.com/", params=params)
        if response.status_code == 200:
            info_dict = response.json()
            with app.app_context():
                movies_count = db.session.execute(db.select(TopMovies)).scalars().all()
                new_movie = TopMovies(title=info_dict["Title"] , year= info_dict['Year'] ,description=info_dict['Plot'] , review="Great Movie is a Must Watch", rating=7 , ranking=len(movies_count)+1 , img_url=info_dict['Poster'])
                db.session.add(new_movie)
                db.session.commit()
        else :
            pass

        return redirect(url_for("home"))

    return render_template("add.html")

@app.route('/delete/<int:movie_id>' , methods=['POST'])
def delete(movie_id):
        movie_del = db.session.execute(db.select(TopMovies).where(TopMovies.id == movie_id)).scalar()
        db.session.delete(movie_del)
        db.session.commit()
        return redirect(url_for("home"))


if __name__ == '__main__':
    app.run(debug=True , use_reloader=False)
