# GUI-Database

The purpose of this database is to create a graphical and accessible database for use in a library. The user can view, add, edit and delete member information, books, and the loans for the members. The application also contains RESTful functionality, using an API to preform the same tasks without the GUI to assist the user.

# Instructions on how to setup the database

Step zero: Download Visual Studio Code from the internet. This is the simplest IDE to use, as the database was built using it. You can use any other IDE of your choice, as long as it supports Python.


Step one: Open the folder in Visual Studio Code, and make sure that the folder matches the one that is open in the terminal. If this matches, ignore the rest of step one. If not, then, using the terminal, access the folder that the database is stored in. For example, "cd "Coursework 2"" (without the surrounding quotation marks).


Step two: Set up a virtual environment. In the terminal, type "python -m venv .venv" (without the quotation marks). Then, for Windows users, type "venv\Scripts\Activate.ps1" (without the quotation marks). For Mac and Linux users, type "source .venv/bin/activate" (without the quotation marks). The virtual environment should be created.


Step three: Install the necessary dependencies. In the terminal, type "pip install flask-sqlalchemy" (without the quotation marks). Please note that the additional dependency needed for the database to run, "requirements.txt", is already included in the program. There is no need to install it again.


Step four: Create the database. In the terminal, type "python create_db.py" (without the quotation marks). If the database has already been created, no new data will be inserted, and a message will appear. To verify if any data was added, run "python try_queries.py" (without the quotation marks). This will print out every book in the database. If no books appear, the database has not been created, or something went wrong during its creation.


Step five: Start Flask. In the terminal, type "flask --app app run --debug (without the quotation marks). This will return a URL (http://127.0.0.1:5000). Copy and paste this into a web browser of your choice to access the GUI of the database. Please note that full functionality is possible without this step with the use of a JSON format, however, it is recommended for the optimal experience.


The database has been fully set up!

# DISCLAIMER

This project is for educational use only. Any and all resemblance to any existing library database or GUI is purely coincidental, and all books used in the database are in the public domain. No copyright laws have been breached.
