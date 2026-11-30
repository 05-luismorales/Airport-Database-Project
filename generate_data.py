
import sqlite3
import random
from pathlib import Path
from datetime import datetime, timedelta


random.seed(42)

database_file = Path(__file__).resolve().parent / "airport.db"

connection = sqlite3.connect(database_file)
connection.execute("PRAGMA foreign_keys = ON")
cursor = connection.cursor()


if cursor.execute("SELECT COUNT(*) FROM Airline").fetchone()[0] > 0:
    connection.close()
    print("The database already contains sample data.")
    raise SystemExit

try:
    # 1. Airlines
    airlines = [
        ("Delta Air Lines", "USA"),
        ("American Airlines", "USA"),
        ("United Airlines", "USA"),
        ("Southwest Airlines", "USA"),
        ("JetBlue Airways", "USA")
    ]

    cursor.executemany(
        "INSERT INTO Airline VALUES (?, ?)", airlines
    )

    # 2. Aircraft
    aircraft = []
    models = [
        ("Boeing 737", 160),
        ("Airbus A320", 150),
        ("Airbus A321", 190)
    ]

    for i, airline in enumerate(airlines):
        for j, (model, capacity) in enumerate(models):
            serial = f"AC{i * 3 + j + 1:03d}"
            aircraft.append(
                (serial, model, capacity, airline[0])
            )

    cursor.executemany(
        "INSERT INTO Aircraft VALUES (?, ?, ?, ?)",
        aircraft
    )

    
    first_names = [
        "James", "Emma", "Michael", "Olivia",
        "William", "Sophia", "Daniel", "Ava",
        "David", "Isabella", "Noah", "Mia",
        "Ethan", "Charlotte", "Lucas"
    ]

    last_names = [
        "Smith", "Johnson", "Brown", "Williams",
        "Jones", "Garcia", "Miller", "Davis",
        "Wilson", "Anderson", "Thomas", "Moore",
        "Martin", "Taylor", "Jackson"
    ]

    def random_name():
        return (
            random.choice(first_names) + " " +
            random.choice(last_names)
        )

    # 3. Employees
    roles = [
        "Pilot",
        "Flight Attendant",
        "Gate Agent",
        "Mechanic",
        "Customer Service Agent"
    ]

    employees = []

    for i in range(1, 31):
        employees.append((
            i,
            random_name(),
            random.choice(roles),
            airlines[(i - 1) % len(airlines)][0]
        ))

    cursor.executemany(
        "INSERT INTO Employee VALUES (?, ?, ?, ?)",
        employees
    )

    # 4. Routes
    destinations = [
        "ATL", "DFW", "IAH", "ORD", "DEN",
        "JFK", "LAX", "MIA", "MCO", "CLT"
    ]

    routes = [
        (i, "BTR", destination)
        for i, destination in enumerate(destinations, 1)
    ]

    cursor.executemany(
        "INSERT INTO Route VALUES (?, ?, ?)",
        routes
    )

    # 5. Terminals
    terminals = [
        ("Terminal A", "Domestic"),
        ("Terminal B", "Domestic")
    ]

    cursor.executemany(
        "INSERT INTO Terminal VALUES (?, ?)",
        terminals
    )

    # 6. Gates
    gates = []

    for terminal, terminal_type in terminals:
        letter = terminal[-1]

        for number in range(1, 6):
            gates.append(
                (terminal, f"{letter}{number}")
            )

    cursor.executemany(
        "INSERT INTO Gate VALUES (?, ?)",
        gates
    )

    # 7. Flights
    flights = []
    base_date = datetime(2026, 12, 1)

    for i in range(1, 51):
        plane = random.choice(aircraft)
        gate = gates[(i - 1) % len(gates)]

        departure = base_date + timedelta(
            days=(i - 1) // 5,
            hours=6 + ((i - 1) % 5) * 3
        )

        arrival = departure + timedelta(
            minutes=random.randint(60, 150)
        )

        status = random.choices(
            ["Scheduled", "Delayed", "Cancelled"],
            weights=[80, 15, 5]
        )[0]

        flights.append((
            i,
            departure.strftime("%Y-%m-%d"),
            departure.strftime("%H:%M"),
            arrival.strftime("%H:%M"),
            status,
            plane[3],
            plane[0],
            random.randint(1, 10),
            gate[0],
            gate[1]
        ))

    cursor.executemany(
        """
        INSERT INTO Flight VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        flights
    )

    # 8. Passengers
    passengers = [
        (i, random_name())
        for i in range(1, 201)
    ]

    cursor.executemany(
        "INSERT INTO Passenger VALUES (?, ?)",
        passengers
    )

    # 9. Reservations
    reservations = []

    active_flights = [
        flight[0] for flight in flights
        if flight[4] != "Cancelled"
    ]

    possible_pairs = [
        (flight_id, passenger_id)
        for flight_id in active_flights
        for passenger_id in range(1, 201)
    ]

    selected_pairs = random.sample(possible_pairs, 300)

    for i, (flight_id, passenger_id) in enumerate(
        selected_pairs, 1
    ):
        if i <= 250:
            status = "Confirmed"
        else:
            status = random.choice(
                ["Pending", "Cancelled"]
            )

        reservations.append((
            i, flight_id, passenger_id, status
        ))

    cursor.executemany(
        "INSERT INTO Reservation VALUES (?, ?, ?, ?)",
        reservations
    )

    # 10. Tickets
    tickets = []
    seat_counts = {}

    for reservation in reservations:
        reservation_id, flight_id, passenger_id, status = (
            reservation
        )

        if status == "Confirmed":
            seat_index = seat_counts.get(flight_id, 0)

            row = seat_index // 6 + 1
            letter = "ABCDEF"[seat_index % 6]
            seat = f"{row}{letter}"

            seat_counts[flight_id] = seat_index + 1

            tickets.append((
                len(tickets) + 1,
                reservation_id,
                flight_id,
                seat
            ))

    cursor.executemany(
        "INSERT INTO Ticket VALUES (?, ?, ?, ?)",
        tickets
    )

    
    violations = cursor.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:
        raise ValueError("Foreign key violations detected.")

    connection.commit()

    print("Sample data generated successfully!")
    print("\nRecords in each table:")
    print("-" * 30)

    tables = [
        "Airline", "Aircraft", "Employee",
        "Route", "Terminal", "Gate", "Flight",
        "Passenger", "Reservation", "Ticket"
    ]

    total = 0

    for table in tables:
        count = cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        total += count
        print(f"{table:<15} {count:>5}")

    print("-" * 30)
    print(f"{'Total records':<15} {total:>5}")
    print("\nForeign key check passed!")

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    connection.close()
