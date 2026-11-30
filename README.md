The Airport Database Management System is a database application designed to manage airport operations, including airlines, aircraft, employees, flights, passengers, reservations, tickets, terminals, and gates.

The system uses a relational database and a Python command-line interface to retrieve, insert, update, and delete information.



\--Project Files--

* test\_queries.sql: Five executable SQL test queries
* Airport\_ER\_Diagram.drawio: Editable ER diagram
* Airport\_ER\_Diagram.png: Exported ER diagram
* schema.sql: Database table definitions
* create\_database.py: Database creation script
* generate\_data.py: Sample data generation
* airport.db: SQLite database
* run\_tests.py: SQL query testing script
* test\_results.txt: SQL query results
* app.py: Main application
* README.md: Project documentation



\--How To Run--

Python 3 must be installed on the computer.
SQLite is included with Python through the sqlite3 module.

Open a terminal in the project folder.

To populate a fresh database:
    python generate\_data.py


To execute the test queries:

&#x20;   python run\_tests.py


To launch the application:

&#x20;   python app.py


If the populated airport.db file is already provided,
the application can be launched directly.



\--Application Functions--

1. Flight Management (Redirects to manage flights)
2. Passenger Management (Redirects to manage passengers)
3. Reservation and Ticket Management (Redirects to manage tickets/reservations)
4. Gate Management (redirects to manage gates)
5. Reports and Test Queries (redirects to manage current reports and test queries)
6. Exit



\--Given Reports--

The system provides five SQL reports:

1. Scheduled flights
2. Passenger list and assigned seats
3. Number of flights per airline
4. Delayed and cancelled flights
5. Aircraft occupancy per flight

