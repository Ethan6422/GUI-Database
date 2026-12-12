from flask import Flask, request, render_template, redirect, url_for, abort, flash         ## Lines 1-6 are necessary imports for the queries to run
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from datetime import date
from models import Book, Member, Loan, engine

app = Flask(__name__)                                                           ## Line 8 links the database to Flask

app.config["SECRET_KEY"] = "dev-only-change-me"                                 ## Allows the feedback box to format correctly on the GUI

## -------------------------------------------------------------------- BOOKS -------------------------------------------------------------------- ##


## ------------------------------ DATA HOLDING AND VALIDATION ------------------------------ ##

def book_dict(book):                ## Defines book dictionary for list_books(), get_book(), add_book() and update_book()
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "genre": book.genre,
        "year published": book.year_published,
        "copies": book.copies,
    }


def read_book(data):                                          ## Tidy the data sent for a book, and list any problems with it (for JSON queries)
    title = str(data.get("title") or "").strip()              ## Used in add_book(), update_book() and edit_book()
    author = str(data.get("author") or "").strip()
    genre = str(data.get("genre") or "").strip()
    year_published = str(data.get("year_published") or "").strip()
    copies = str(data.get("copies") or "").strip()
    errors = []
    if title == "":
        errors.append("Please enter the book's title.")
    elif len(title) > 200:
        errors.append("The book's title must be 200 characters or less.")
    if author == "":
        errors.append("Please enter the author's name.")
    elif len(author) > 200:
        errors.append("The author's name must be 200 characters or less.")
    if genre == "":
        errors.append("Please enter the genre of the book.")
    elif len(genre) > 50:
        errors.append("The genre must be 50 characters or less.")
    if year_published == "":
        errors.append("Please enter the year the book was published")
    elif not year_published.isdigit():
        errors.append("The year the book was published must be a number")
    elif int(year_published) < 0:
        errors.append("The year the book was published must be a positive number")
    if copies == "":
        errors.append("Please enter the number of copies of the book")
    elif not copies.isdigit():
        errors.append("The number of copies of the book must be a number")
    elif int(copies) < 0:
        errors.append("The number of copies of the book must be a positive number")

    if not errors:
        year_published = int(year_published)
        copies = int(copies)

    return {"title": title, "author": author, "genre": genre, "year_published": year_published, "copies": copies}, errors


def check_book(form):                                               ## Tidy the values sent by the book form, and list any problems with them (for GUI queries)
    title = form.get("title", "").strip()                           ## Used in new_book()
    author = form.get("author", "").strip()
    genre = form.get("genre", "").strip()
    year_published = form.get("year_published", "").strip()
    copies = form.get("copies", "").strip()
    errors = []
    if title == "":
        errors.append("Please enter the title of the book")
    elif len(title) > 200:
        errors.append("The title of the book must be 200 characters or less")
    if author == "":
        errors.append("Please enter the author of the book")
    elif len(author) > 200:
        errors.append("The author of the book must be 200 characters or less")
    if genre == "":
        errors.append("Please enter the genre of the book")
    elif len(genre) > 50:
        errors.append("The genre of the book must be 50 characters or less")
    if year_published == "":
        errors.append("Please enter the year the book was published")
    elif not year_published.isdigit():
        errors.append("The year the book was published must be a number")
    elif int(year_published) < 0:
        errors.append("The year the book was published must be a positive number")
    if copies == "":
        errors.append("Please enter the number of copies of the book")
    elif not copies.isdigit():
        errors.append("The number of copies of the book must be a number")
    elif int(copies) < 0:
        errors.append("The number of copies of the book must be a positive number")

    if not errors:
        year_published = int(year_published)
        copies = int(copies)

    return {"title": title, "author": author, "genre": genre, "year_published": year_published, "copies": copies}, errors


## ------------------------------ JSON QUERIES ------------------------------ ##

@app.get("/api/books")                        ## Gets all books and orders them by ID
def list_books():
    with Session(engine) as session:
        stmt = select(Book).order_by(Book.id)
        result = []
        for book in session.scalars(stmt):
            result.append(book_dict(book))
        return result


@app.get("/api/books/<int:book_id>")        ## Gets a specific book by ID
def get_book(book_id):
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            return {"error": "Book not found"}, 404
        return book_dict(book)


@app.post("/api/book")                            ## Posts a new book using JSON. See api_requests.py
def add_book():
    data = request.get_json(silent=True) or {}
    fields, errors = read_book(data)
    if errors:
        return {"errors": errors}, 400
    with Session(engine) as session:
        existing_book = session.scalar(
            select(Book.id).where(Book.title == fields["title"])
        )
        if existing_book is not None:
            return {"error": "A book with this title already exists."}, 409
        book = Book(**fields)
        session.add(book)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return {"error": "A book with this title already exists."}, 409
        return book_dict(book), 201


@app.put("/api/book/<int:book_id>")         ## Updates a book using JSON. See api_requests.py
def update_book(book_id):
    data = request.get_json(silent=True) or {}
    fields, errors = read_book(data)
    if errors:
        return {"errors": errors}, 400
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            return {"error": "Book not found"}, 404
        existing_book = session.scalar(
            select(Book.id).where(Book.title == fields["title"], Book.id != book_id)
        )
        if existing_book is not None:
            return {"error": "A book with this title already exists."}, 409
        book.title = fields["title"]
        book.author = fields["author"]
        book.genre = fields["genre"]
        book.year_published = fields["year_published"]
        book.copies = fields["copies"]
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return {"error": "A book with this title already exists."}, 409
        return book_dict(book)


@app.delete("/api/book/<int:book_id>")          ## Deletes a book using JSON. See api_requests.py
def delete_book(book_id):
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            return {"error": "Book not found"}, 404
        session.delete(book)
        session.commit()
        return "", 204


## ------------------------------ GUI QUERIES ------------------------------ ##

@app.get("/")      ## Redirects to the books page. This is because it will be the most common page used. The user will be able to access other
def home():        ## pages from this page
    return redirect(url_for("books"))


@app.get("/books")      ## Gets all books and orders them alphabetically
def books():
    with Session(engine) as session:
        books = session.scalars(select(Book).order_by(Book.title)).all()
    return render_template("books.html", books=books)


@app.get("/books/<int:book_id>")                ## Displays a books details when clicked on the books page
def show_book(book_id):
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            abort(404)
        return render_template("book_detail.html", book=book)


@app.route("/books/new", methods=["GET", "POST"])        ## Displays a form to add a new book to the database
def new_book():
    values = {"title": "", "author": "", "genre": "", "year_published": "", "copies": ""}
    errors = []
    if request.method == "POST":
        values, errors = check_book(request.form)
        if not errors:
            with Session(engine) as session:                
                existing_book = session.scalar(select(Book.id).where(Book.title == values["title"])
                )
                if existing_book is not None:
                    errors.append("A book with this title already exists. Please edit the existing book instead.")
                else:
                    session.add(Book(**values))
                    try:
                        session.commit()
                        flash(f"{values['title']} was added.")
                        return redirect(url_for("books"))
                    except IntegrityError:
                        session.rollback()
                        errors.append("A book with this title already exists. Please edit the existing book instead.")

    return render_template("book_form.html", book=None, values=values, errors=errors)


@app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])            ## Edits a specific book's attributes, but not its ID. Uses the form page
def edit_book(book_id):
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            abort(404)
        values = {"title": book.title, "author": book.author, "genre": book.genre, "year_published": book.year_published, "copies": book.copies}
        errors = []
        if request.method == "POST":
            values, errors = read_book(request.form)
            if not errors:
                existing_book = session.scalar(
                    select(Book.id).where(Book.title == values["title"], Book.id != book_id)
                )
                if existing_book is not None:
                    errors.append("A book with this title already exists.")
                    return render_template("book_form.html", heading=f"Edit {book.title}",
                                           values=values, errors=errors, cancel=url_for("show_book", book_id=book_id))
                book.title = values["title"]
                book.author = values["author"]
                book.genre = values["genre"]
                book.year_published = values["year_published"]
                book.copies = values["copies"]
                try:
                    session.commit()
                    flash("Changes saved.")
                    return redirect(url_for("books", book_id=book_id))
                except IntegrityError:
                    session.rollback()
                    errors = ["Copies cannot be less than 0."]
        return render_template("book_form.html", heading=f"Edit {book.title}",
                               values=values, errors=errors, cancel=url_for("show_book", book_id=book_id))


@app.route("/books/<int:book_id>/delete", methods=["GET", "POST"])          ## Deletes a book permanently from the database. A confirmation page 
def remove_book(book_id):                                                   ## appears before anything is deleted
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            abort(404)
        if request.method == "POST":
            title = book.title
            session.delete(book)
            session.commit()
            flash(f"Deleted {book.title} from the library.")
            return redirect(url_for("books"))
        return render_template("confirm_delete_book.html", book=book)


## -------------------------------------------------------------------- MEMBERS -------------------------------------------------------------------- ##


## ------------------------------ DATA HOLDING AND VALIDATION ------------------------------ ##

def member_dict(member):                ## Defines member dictionary for list_members(), get_member(), add_member() and
    return {                            ## update_member()
        "id": member.id,
        "name": member.name,
        "email": member.email,
        "phone": member.phone,
        "contact_by": member.contact_by,
        "joined_on": member.joined_on,
    }


def loan_dict(loan):                        ## Defines loan dictionary for member_loans() in the members section, and
    return {                                ## list_loans(), get_loan(), add_loan() and update_loan() in the loans section
        "id": loan.id,
        "book id": loan.book_id,
        "borrowed on": loan.borrowed_on,
        "due on": loan.due_on,
        "returned on": loan.returned_on,
    }


def read_member(data):                                          ## Tidy the data sent for a member, and list any problems with it (for JSON queries).
    name = str(data.get("name") or "").strip()                  ## Used in add_member(), update_member() and edit_member()
    email = str(data.get("email") or "").strip().lower()
    phone = str(data.get("phone") or "").strip() or None
    contact_by = str(data.get("contact_by") or "").strip()
    joined_on = str(data.get("joined_on") or "").strip().lower()
    errors = []
    if name == "":
        errors.append("Please enter the member's name.")
    elif len(name) > 200:
        errors.append("The member's name must be 200 characters or less.")
    if email == "":
        errors.append("Please enter the member's email address.")
    elif len(email) > 250:
        errors.append("The email address must be 250 characters or less.")
    elif "@" not in email or "." not in email:
        errors.append("Please enter a valid email address.")
    if phone is not None and len(phone) > 15:
        errors.append("The phone number must be 15 characters or less.")
    if contact_by not in ("Email", "Phone", "Letter", "Any"):
        errors.append("Please select a valid preferred contact method.")
    if joined_on == "":
        errors.append("Please enter the member's join date.")
        
    return {"name": name, "email": email, "phone": phone, "contact_by": contact_by, "joined_on": joined_on}, errors


def check_member(form):                                     ## Tidy the values sent by the member form, and list any problems with them (for GUI queries).
    name = form.get("name", "").strip()                     ## Used in new_member()
    email = form.get("email", "").strip().lower()
    phone = form.get("phone", "").strip() or None
    contact_by = form.get("contact_by", "").strip()
    joined_on = form.get("joined_on", "").strip()
    errors = []

    if name == "":
        errors.append("Please enter the member's name.")
    elif len(name) > 200:
        errors.append("The member's name must be 200 characters or less.")
    if email == "":
        errors.append("Please enter the member's email address.")
    elif len(email) > 250:
        errors.append("The email address must be 250 characters or less.")
    elif "@" not in email or "." not in email:
        errors.append("Please enter a valid email address.")
    if phone is not None and len(phone) > 15:
        errors.append("The phone number must be 15 characters or less.")
    if contact_by not in ("Email", "Phone", "Letter", "Any"):
        errors.append("Please select a valid preferred contact method.")
    if joined_on == "":
        errors.append("Please enter the member's join date.")

    return {"name": name, "email": email, "phone": phone, "contact_by": contact_by, "joined_on": joined_on}, errors


def loans_for(session, member_id):              ## Gets all loans from a member and orders them based on the earliest ordered.
    stmt = (                                    ## Used in member_loans(member_id)
        select(Loan)
        .where(Loan.member_id == member_id)
        .order_by(Loan.borrowed_on.desc(), Loan.id.desc())
    )
    return session.scalars(stmt).all()


## ------------------------------ JSON QUERIES ------------------------------ ##

@app.get("/api/members")                        ## Gets all members and orders them by ID
def list_members():
    with Session(engine) as session:
        stmt = select(Member).order_by(Member.id)
        result = []
        for member in session.scalars(stmt):
            result.append(member_dict(member))
        return result


@app.get("/api/members/<int:member_id>")        ## Gets a specific member by ID
def get_member(member_id):
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            return {"error": "Member not found"}, 404
        return member_dict(member)


@app.get("/api/members/<int:member_id>/loans")          ## Returns a specific member's loans, sorted by the most recent loan first
def member_loans(member_id):
    with Session(engine) as session:
        if session.get(Member, member_id) is None:
            return {"error": "Member not found"}, 404
        result = []
        for loan in loans_for(session, member_id):
            result.append(loan_dict(loan))
        return result


@app.post("/api/member")                            ## Posts a new member using JSON. See api_requests.py
def add_member():
    data = request.get_json(silent=True) or {}
    fields, errors = read_member(data)
    if errors:
        return {"errors": errors}, 400
    with Session(engine) as session:
        member = Member(**fields)
        session.add(member)
        session.commit()
        return member_dict(member), 201


@app.put("/api/member/<int:member_id>")         ## Updates a member using JSON. See api_requests.py
def update_member(member_id):
    data = request.get_json(silent=True) or {}
    fields, errors = read_member(data)
    if errors:
        return {"errors": errors}, 400
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            return {"error": "Member not found"}, 404
        member.name = fields["name"]
        member.email = fields["email"]
        member.phone = fields["phone"]
        member.contact_by = fields["contact_by"]
        member.joined_on = fields["joined_on"]
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return {"error": "That email is already used."}, 409
        return member_dict(member)


@app.delete("/api/member/<int:member_id>")          ## Deletes a member using JSON. See api_requests.py
def delete_member(member_id):
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            return {"error": "Member not found"}, 404
        session.delete(member)
        session.commit()
        return "", 204


## ------------------------------ GUI QUERIES ------------------------------ ##

@app.get("/members")      ## Gets all members and orders them alphabetically
def members():
    with Session(engine) as session:
        members = session.scalars(select(Member).order_by(Member.name)).all()
    return render_template("members.html", members=members)


@app.get("/members/<int:member_id>")                     ## Displays a member's details and their loans when clicked on the members page
def show_member(member_id):
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            abort(404)
        return render_template("member_detail.html", member=member)


@app.route("/members/new", methods=["GET", "POST"])        ## Displays a form to add a new member to the database
def new_member():
    values = {"name": "", "email": "", "phone": "", "contact_by": "", "joined_on": ""}
    errors = []
    if request.method == "POST":
        values, errors = check_member(request.form)
        if not errors:
            with Session(engine) as session:
                existing_member = session.scalar(
                    select(Member.id).where(Member.email == values["email"])
                )
                if existing_member is not None:
                    errors.append("A member with this email already exists.")
                else:
                    session.add(Member(**values))
                    try:
                        session.commit()
                        flash(f"{values['name']} was added.")
                        return redirect(url_for("members"))
                    except IntegrityError:
                        session.rollback()
                        errors.append("A member with this email already exists.")

    return render_template("member_form.html", heading=f"Add a member", member=None, values=values, errors=errors)


@app.route("/members/<int:member_id>/edit", methods=["GET", "POST"])            ## Edits a specific member's attributes, but not its ID. Uses the form page
def edit_member(member_id):
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            abort(404)
        values = {"name": member.name, "email": member.email, "phone": member.phone, "contact_by": member.contact_by, "joined_on": member.joined_on}
        errors = []
        if request.method == "POST":
            values, errors = read_member(request.form)
            if not errors:
                member.name = values["name"]
                member.email = values["email"]
                member.phone = values["phone"]
                member.contact_by = values["contact_by"]
                member.joined_on = values["joined_on"]
                try:
                    session.commit()
                    flash("Changes saved.")
                    return redirect(url_for("members", member_id=member_id))
                except IntegrityError:
                    session.rollback()
                    errors = ["That email is already used."]
        return render_template("member_form.html", heading=f"Edit {member.name}",
                               values=values, errors=errors, cancel=url_for("show_member", member_id=member_id))


@app.route("/members/<int:member_id>/delete", methods=["GET", "POST"])          ## Deletes a member permanently from the database. A confirmation page
def remove_member(member_id):                                                   ## appears before anything is deleted
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            abort(404)
        if request.method == "POST":
            name = member.name
            session.delete(member)
            session.commit()
            flash(f"Deleted {name} and their loans.")
            return redirect(url_for("members"))
        return render_template("confirm_delete_member.html", member=member)


## -------------------------------------------------------------------- LOANS -------------------------------------------------------------------- ##


## ------------------------------ DATA HOLDING AND VALIDATION ------------------------------ ##

def read_loan(data):                                          ## Tidy the data sent for a loan, and list any problems with it (for JSON queries).
    book_id = str(data.get("book_id") or "").strip()          ## Used in add_loan() and update_loan()
    member_id = str(data.get("member_id") or "").strip()
    borrowed_on = str(data.get("borrowed_on") or "").strip()
    due_on = str(data.get("due_on") or "").strip()
    returned_on = str(data.get("returned_on") or "").strip() or None
    errors = []
    with Session(engine) as session:
        if book_id == "":
            errors.append("Please enter the book ID.")
        elif session.get(Book, book_id) is None:
            errors.append("Please select an existing book.")
        if member_id == "":
            errors.append("Please enter the member ID.")
        elif session.get(Member, member_id) is None:
            errors.append("Please select an existing member.")
    if borrowed_on == "":
        errors.append("Please enter when the book was borrowed (when the loan was issued).")
    if due_on == "":
        errors.append("Please enter when the book is due back.")
    
    return {"book_id": book_id, "member_id": member_id, "borrowed_on": borrowed_on, "due_on": due_on, "returned_on": returned_on}, errors


def check_loan(form):                                               ## Tidy the values sent by the loan form, and list any problems with them (for GUI queries).
    values = {                                                      ## Used in new_loan() and edit_loan()
        "book_id": form.get("book_id", "").strip(),
        "member_id": form.get("member_id", "").strip(),
        "borrowed_on": form.get("borrowed_on", "").strip(),
        "due_on": form.get("due_on", "").strip(),
        "returned_on": form.get("returned_on", "").strip() or None,
    }
    errors = []

    for field, label in (("book_id", "book"), ("member_id", "member")):
        try:
            values[field] = int(values[field])
            if values[field] <= 0:
                raise ValueError
        except ValueError:
            errors.append("Please select a valid " + label + ".")

    dates = {}
    for field, label in (("borrowed_on", "borrowed"), ("due_on", "due")):
        try:
            dates[field] = date.fromisoformat(values[field])
        except ValueError:
            errors.append("Please enter a valid " + label + " date.")

    if "borrowed_on" in dates and "due_on" in dates and dates["due_on"] < dates["borrowed_on"]:
        errors.append("The due date cannot be before the borrowed date.")
    if values["returned_on"]:
        try:
            dates["returned_on"] = date.fromisoformat(values["returned_on"])
        except ValueError:
            errors.append("Please enter a valid returned date.")
        if "borrowed_on" in dates and "returned_on" in dates and dates["returned_on"] < dates["borrowed_on"]:
            errors.append("The returned date cannot be before the borrowed date.")

    return values, errors


## ------------------------------ JSON QUERIES ------------------------------ ##

@app.get("/api/loans")                        ## Gets all loans and orders them by ID
def list_loans():
    with Session(engine) as session:
        stmt = select(Loan).order_by(Loan.id)
        result = []
        for loan in session.scalars(stmt):
            result.append(loan_dict(loan))
        return result


@app.get("/api/loans/<int:loan_id>")        ## Gets a specific loan by ID
def get_loan(loan_id):
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            return {"error": "Loan not found"}, 404
        return loan_dict(loan)


@app.post("/api/loan")                            ## Posts a new loan using JSON. See api_requests.py
def add_loan():
    data = request.get_json(silent=True) or {}
    fields, errors = read_loan(data)
    if errors:
        return {"errors": errors}, 400
    with Session(engine) as session:
        loan = Loan(**fields)
        session.add(loan)
        session.commit()
        return loan_dict(loan), 201


@app.put("/api/loan/<int:loan_id>")         ## Updates a loan using JSON. See api_requests.py
def update_loan(loan_id):
    data = request.get_json(silent=True) or {}
    fields, errors = read_loan(data)
    if errors:
        return {"errors": errors}, 400
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            return {"error": "Loan not found"}, 404
        loan.book_id = fields["book_id"]
        loan.member_id = fields["member_id"]
        loan.borrowed_on = fields["borrowed_on"]
        loan.due_on = fields["due_on"]
        loan.returned_on = fields["returned_on"]
        session.commit()
        return loan_dict(loan)


@app.delete("/api/loan/<int:loan_id>")          ## Deletes a loan using JSON. See api_requests.py
def delete_loan(loan_id):
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            return {"error": "Loan not found"}, 404
        session.delete(loan)
        session.commit()
        return "", 204


## ------------------------------ GUI QUERIES ------------------------------ ##

@app.get("/loans")      ## Gets all loans and orders them by their loan ID
def loans():
    with Session(engine) as session:
        loans = session.scalars(select(Loan).order_by(Loan.id)).all()
    return render_template("loans.html", loans=loans)


@app.get("/loans/<int:loan_id>")                ## Displays a loans details when clicked on the loans page
def show_loan(loan_id):
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            abort(404)
        book = session.get(Book, loan.book_id)
        if book is None:
            abort(404)
        member = session.get(Member, loan.member_id)
        if member is None:
            abort(404)
        return render_template("loans_detail.html", loan=loan, book=book, member=member)


@app.route("/loans/new", methods=["GET", "POST"])                   ## Displays a form to add a new loan to the database
def new_loan():
    values = {"book_id": "", "member_id": "", "borrowed_on": "", "due_on": ""}
    errors = []
    with Session(engine) as session:
        books = session.scalars(select(Book).order_by(Book.title)).all()
        members = session.scalars(select(Member).order_by(Member.name)).all()

        if request.method == "POST":
            values, errors = check_loan(request.form)
            if not errors:
                if session.get(Book, values["book_id"]) is None:
                    errors.append("Please select an existing book.")
                if session.get(Member, values["member_id"]) is None:
                    errors.append("Please select an existing member.")
                if not errors:
                    session.add(Loan(**values))
                    session.commit()
                    flash("Loan was added.")
                    return redirect(url_for("loans"))

        return render_template(
            "loans_form.html",
            values=values,
            books=books,
            members=members,
            errors=errors,
        )


@app.route("/loans/<int:loan_id>/edit", methods=["GET", "POST"])            ## Edits a specific loan's attributes, but not its ID. Uses the form page
def edit_loan(loan_id):
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            abort(404)
        values = {"book_id": loan.book_id, "member_id": loan.member_id, "borrowed_on": loan.borrowed_on, "due_on": loan.due_on, "returned_on": loan.returned_on}
        errors = []
        books = session.scalars(select(Book).order_by(Book.title)).all()
        members = session.scalars(select(Member).order_by(Member.name)).all()
        if request.method == "POST":
            values, errors = check_loan(request.form)
            if not errors:
                if session.get(Book, values["book_id"]) is None:
                    errors.append("Please select an existing book.")
                if session.get(Member, values["member_id"]) is None:
                    errors.append("Please select an existing member.")
            if not errors:
                loan.book_id = values["book_id"]
                loan.member_id = values["member_id"]
                loan.borrowed_on = values["borrowed_on"]
                loan.due_on = values["due_on"]
                loan.returned_on = values["returned_on"]
                try:
                    session.commit()
                    flash("Changes saved.")
                    return redirect(url_for("loans", loan_id=loan_id))
                except IntegrityError:
                    session.rollback()
                    errors = ["The due date and/or the return date cannot be before the borrow date."]
        return render_template(
            "loans_form.html",
            heading=f"Edit loan {loan.id}",
            values=values,
            books=books,
            members=members,
            errors=errors,
            cancel=url_for("show_loan", loan_id=loan_id),
        )


@app.route("/loans/<int:loan_id>/delete", methods=["GET", "POST"])               ## Deletes a loan permanently from the database. A confirmation page
def remove_loan(loan_id):                                                        ## appears before anything is deleted
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            abort(404)
        book = session.get(Book, loan.book_id)
        if book is None:
            abort(404)
        member = session.get(Member, loan.member_id)
        if member is None:
            abort(404)
        if request.method == "POST":
            id = loan.id
            session.delete(loan)
            session.commit()
            flash(f"Deleted Loan {id}.")
            return redirect(url_for("loans"))
        return render_template("confirm_delete_loan.html", loan=loan, member=member, book=book)


if __name__ == "__main__":          ## Allows the program to run
    app.run(debug=True)