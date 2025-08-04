import pandas as pd
from dateutil.easter import easter

movies=pd.read_csv('../data/clean_datasets/clean_movies_dataset.csv')


western_countries = ["Andorra",
    "Antigua and Barbuda","Argentina",
    "Australia","Austria",
    "Bahamas","Barbados",
    "Belgium","Belize",
    "Bolivia","Brazil",
    "Canada","Chile",
    "Colombia","Costa Rica",
    "Croatia","Cuba",
    "Cyprus","Czech Republic",
    "Denmark","Dominica",
    "Dominican Republic",
    "Ecuador","El Salvador",
    "Estonia", "Finland",
    "France","Germany",
    "Greece","Grenada",
    "Guatemala","Haiti",
    "Honduras","Hungary",
    "Iceland","Ireland",
    "Italy","Jamaica",
    "Latvia","Liechtenstein",
    "Lithuania","Luxembourg",
    "Malta","Mexico",
    "Monaco","Netherlands",
    "New Zealand","Nicaragua",
    "Norway","Panama",
    "Paraguay","Peru",
    "Poland","Portugal",
    "St. Kitts and Nevis",
    "St. Lucia",
    "St. Vincent",
    "San Marino",
    "Slovakia",
    "Slovenia",
    "Spain",
    "Suriname",
    "Sweden",
    "Switzerland",
    "Trinidad and Tobago",
    "United Kingdom",
    "United States",
    "Uruguay",
    "Vatican City",
    "Venezuela"]

def country_type(country):
    return country.title()

