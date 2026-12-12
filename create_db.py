import json
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Base, Book, Member, Loan, engine         ## Essential imports so that the database is created without issues

Base.metadata.create_all(engine)                        ## Creates the engine required for the database to be created, and to run queries with

with open("library.json", encoding="utf-8") as f:
    data = json.load(f)["data"]

with Session(engine) as session:
    if session.scalars(select(Book)).first() is None:                           ## Checks whether the first book in the database has values. If it
        session.add_all([Book(**book) for book in data["books"]])               ## doesn't, then the program fills the database with the values in
        session.add_all([Member(**member) for member in data["members"]])       ## the JSON file "library.json"
        session.add_all([Loan(**loan) for loan in data["loans"]])
        session.commit()
        print("Database created:", len(data["books"]), "books,", len(data["members"]), "members,", len(data["loans"]), "loans.")
    else:
        print("Database already exists. No changes made.")      ## If the first book has values, nothing changes as the database has already been created