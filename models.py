from sqlalchemy import create_engine, Column, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass

## In terms of data size, all data point are given just above what is needed. For example, "Phone" in Member
## is given 15 characters, but realistically only needs 13. This is to properly ensure that all data can
## be inserted without any issues

class Book(Base):                                       ## Creates the books table
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    author = Column(String(200), nullable=False)
    genre = Column(String(50), nullable=False)
    year_published = Column(Integer, nullable=False)
    copies = Column(Integer, nullable=False)

    loans = relationship("Loan", back_populates="book",
                        cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Book {self.id}: {self.title} by {self.author}>"   ## Controls how a book looks when printed

class Member(Base):                                    ## Creates the members table
    __tablename__ = "members"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    email = Column(String(250), unique=True, nullable=False)
    phone = Column(String(15))
    contact_by = Column(String(6), nullable=False)
    joined_on = Column(String(10), nullable=False)

    loans = relationship("Loan", back_populates="member",
                        cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Member {self.id}: {self.name}>"       ## Controls how a member looks when printed


class Loan(Base):                                   ## Creates the loans table
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    borrowed_on = Column(String(10), nullable=False)
    due_on = Column(String(10), nullable=False)
    returned_on = Column(String(10))

    book = relationship("Book", back_populates="loans")
    member = relationship("Member", back_populates="loans")

    def __repr__(self):
        return f"<Loan {self.id} Book ID: {self.book_id}, Member ID: {self.member_id}>"  ## Controls how a loan looks when printed

engine = create_engine("sqlite:///library.db")