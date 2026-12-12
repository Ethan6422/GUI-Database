from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Book, Member, engine

with Session(engine) as session:                ## An initial test to check whether data was inserted into the database. If this
    ## Every book in the library.               ## query works, it is safe to assume all data has been inserted into the database
    stmt = select(Book)
    for book in session.scalars(stmt):
        print(f"{book.id} {book.title} by {book.author}, in the genre {book.genre}, published in {book.year_published}, with {book.copies} copies available.")

with Session(engine) as session:                        ## For the Week 10 Checkpoint, this query is to validate that each member's preferred contact
    ## Every member's preferred contact method.         ## method has been correctly inserted into the database
    stmt = select(Member)
    for member in session.scalars(stmt):
        print(f"{member.contact_by}")