import requests

BASE = "http://127.0.0.1:5000"


def show(method, path, data=None):                                  ## Send one request, then print the status code and the JSON that came back
    response = requests.request(method, BASE + path, json=data)
    print(method, path, "->", response.status_code)
    if response.text:
        print("  ", response.json())

## ------------------------- BOOKS ------------------------- ##

##show("POST", "/api/book", {"title": "Harry Potter", "author": "J.K.", "genre": "Adventure", "year_published": "1999", "copies": 2})      ## add_book() in app.py
##show("PUT", "/api/book/26", {"title": "HP", "author": "J.K.", "genre": "Adventure", "year_published": "1999", "copies": 2})          ## update_book() in app.py
show("DELETE", "/api/book/26")           ## delete_book() in app.py

## ------------------------- MEMBERS ------------------------- ##

##show("POST", "/api/member", {"name": "David Battie", "email": "david@example.com", "phone": "07937483", "contact_by": "Letter", "joined_on": "2026-11-11"})     ## add_member() in app.py
##show("PUT", "/api/member/20", {"name": "Dave", "email": "david@example.com", "phone": "07937483", "contact_by": "Email", "joined_on": "2026-11-11"})            ## update_member() in app.py
##show("DELETE", "/api/member/22")                 ## delete_member() in app.py

## ------------------------- LOANS ------------------------- ##

##show("POST", "/api/loan", {"book_id": "27", "member_id": "20", "borrowed_on": "2026-11-11", "due_on": "2026-11-21"})        ## add_loan() in app.py
##show("PUT", "/api/loan/39", {"book_id": "27", "member_id": "20", "borrowed_on": "2026-11-11", "due_on": "2026-11-21", "returned_on": "2026-11-20"})     ## update_loan() in app.py
##show("DELETE", "/api/loan/47")      ## delete_loan() in app.py