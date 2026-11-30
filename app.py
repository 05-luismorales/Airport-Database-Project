
import sqlite3
from pathlib import Path
from datetime import datetime


database_file = Path(__file__).resolve().parent / "airport.db"

if not database_file.exists():
    raise SystemExit("Airport database not found.")

connection = sqlite3.connect(database_file)
connection.execute("PRAGMA foreign_keys = ON")
cursor = connection.cursor()



def display(sql, parameters=()):
    cursor.execute(sql, parameters)

    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    if not rows:
        print("\nNo records found.")
        return

    widths = [len(column) for column in columns]

    for row in rows:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(str(value)))

    print()
    print(" | ".join(
        column.ljust(widths[i])
        for i, column in enumerate(columns)
    ))

    print("-+-".join("-" * width for width in widths))

    for row in rows:
        print(" | ".join(
            str(value).ljust(widths[i])
            for i, value in enumerate(row)
        ))

    print(f"\nTotal records: {len(rows)}")



def modify(sql, parameters=()):
    cursor.execute(sql, parameters)
    connection.commit()

    if cursor.rowcount == 0:
        print("\nNo matching record found.")
    else:
        print("\nOperation completed successfully!")



def required_input(prompt):
    value = input(prompt).strip()

    if not value:
        raise ValueError("Input cannot be empty.")

    return value


# 1. Flight Management
def flight_management():
    while True:
        print("\n===== FLIGHT MANAGEMENT =====")
        print("1. View all flights")
        print("2. Search for a flight")
        print("3. Add a flight")
        print("4. Update flight status")
        print("5. Delete a flight")
        print("0. Return to main menu")

        choice = input("Enter choice: ")

        try:
            if choice == "1":
                display("""
                    SELECT f.id, f.airline_name,
                           r.destination, f.date,
                           f.departure_time, f.status,
                           f.gate_name
                    FROM Flight f
                    JOIN Route r
                        ON f.route_id = r.route_id
                    ORDER BY f.id
                """)

            elif choice == "2":
                flight_id = int(input("Flight ID: "))

                display(
                    "SELECT * FROM Flight WHERE id = ?",
                    (flight_id,)
                )

            elif choice == "3":
                display("SELECT * FROM Airline")
                airline = required_input("Airline name: ")

                display("""
                    SELECT serial_number, model, capacity
                    FROM Aircraft
                    WHERE airline_name = ?
                """, (airline,))

                aircraft = required_input("Aircraft serial: ")

                display("SELECT * FROM Route")
                route_id = int(input("Route ID: "))

                display("SELECT * FROM Gate")
                terminal = required_input("Terminal name: ")
                gate = required_input("Gate name: ")

                date = input("Date (YYYY-MM-DD): ")
                departure = input("Departure (HH:MM): ")
                arrival = input("Arrival (HH:MM): ")

                datetime.strptime(date, "%Y-%m-%d")
                datetime.strptime(departure, "%H:%M")
                datetime.strptime(arrival, "%H:%M")

                modify("""
                    INSERT INTO Flight (
                        date, departure_time, arrival_time,
                        status, airline_name, aircraft_serial,
                        route_id, terminal_name, gate_name
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    date, departure, arrival, "Scheduled",
                    airline, aircraft, route_id,
                    terminal, gate
                ))

            elif choice == "4":
                flight_id = int(input("Flight ID: "))

                print("Scheduled, Delayed, Cancelled,")
                print("Departed, Arrived")

                status = input("New status: ").strip().title()

                modify("""
                    UPDATE Flight
                    SET status = ?
                    WHERE id = ?
                """, (status, flight_id))

            elif choice == "5":
                flight_id = int(input("Flight ID: "))

                confirm = input("Confirm deletion (y/n): ")

                if confirm.lower() == "y":
                    modify(
                        "DELETE FROM Flight WHERE id = ?",
                        (flight_id,)
                    )

            elif choice == "0":
                return

            else:
                print("Invalid choice.")

        except (sqlite3.Error, ValueError) as error:
            connection.rollback()
            print("Error:", error)


# 2. Passenger Management
def passenger_management():
    while True:
        print("\n===== PASSENGER MANAGEMENT =====")
        print("1. View all passengers")
        print("2. Search passengers")
        print("3. Register a passenger")
        print("4. Update passenger name")
        print("5. Delete a passenger")
        print("0. Return to main menu")

        choice = input("Enter choice: ")

        try:
            if choice == "1":
                display("SELECT * FROM Passenger ORDER BY id")

            elif choice == "2":
                name = input("Enter passenger name: ")

                display("""
                    SELECT * FROM Passenger
                    WHERE name LIKE ?
                """, (f"%{name}%",))

            elif choice == "3":
                name = required_input("Passenger name: ")

                modify("""
                    INSERT INTO Passenger (name)
                    VALUES (?)
                """, (name,))

                print("Passenger ID:", cursor.lastrowid)

            elif choice == "4":
                passenger_id = int(input("Passenger ID: "))
                name = required_input("New name: ")

                modify("""
                    UPDATE Passenger
                    SET name = ?
                    WHERE id = ?
                """, (name, passenger_id))

            elif choice == "5":
                passenger_id = int(input("Passenger ID: "))

                confirm = input("Confirm deletion (y/n): ")

                if confirm.lower() == "y":
                    modify("""
                        DELETE FROM Passenger
                        WHERE id = ?
                    """, (passenger_id,))

            elif choice == "0":
                return

            else:
                print("Invalid choice.")

        except (sqlite3.Error, ValueError) as error:
            connection.rollback()
            print("Error:", error)


# 3. Reservation and Ticket Management
def reservation_management():
    while True:
        print("\n===== RESERVATION MANAGEMENT =====")
        print("1. View reservations")
        print("2. Create a reservation")
        print("3. Issue a ticket")
        print("4. Cancel a reservation")
        print("5. View tickets")
        print("0. Return to main menu")

        choice = input("Enter choice: ")

        try:
            if choice == "1":
                display("""
                    SELECT r.id, p.name,
                           r.flight_id, r.status
                    FROM Reservation r
                    JOIN Passenger p
                        ON r.passenger_id = p.id
                    ORDER BY r.id
                """)

            elif choice == "2":
                passenger_id = int(input("Passenger ID: "))
                flight_id = int(input("Flight ID: "))

                flight = cursor.execute("""
                    SELECT status FROM Flight WHERE id = ?
                """, (flight_id,)).fetchone()

                if not flight:
                    print("Flight not found.")
                    continue

                if flight[0] not in ("Scheduled", "Delayed"):
                    print("This flight is not open for booking.")
                    continue

                modify("""
                    INSERT INTO Reservation (
                        flight_id, passenger_id, status
                    )
                    VALUES (?, ?, 'Pending')
                """, (flight_id, passenger_id))

                print("Reservation ID:", cursor.lastrowid)

            elif choice == "3":
                reservation_id = int(input("Reservation ID: "))

                reservation = cursor.execute("""
                    SELECT r.flight_id, r.status,
                           f.status, a.capacity
                    FROM Reservation r
                    JOIN Flight f ON r.flight_id = f.id
                    JOIN Aircraft a
                        ON f.aircraft_serial = a.serial_number
                    WHERE r.id = ?
                """, (reservation_id,)).fetchone()

                if not reservation:
                    print("Reservation not found.")
                    continue

                flight_id, status, flight_status, capacity = reservation

                if status == "Cancelled":
                    print("Reservation is cancelled.")
                    continue

                if flight_status not in ("Scheduled", "Delayed"):
                    print("Flight is not open for ticketing.")
                    continue

                booked = cursor.execute("""
                    SELECT COUNT(*) FROM Ticket
                    WHERE flight_id = ?
                """, (flight_id,)).fetchone()[0]

                if booked >= capacity:
                    print("Flight is fully booked.")
                    continue

                seat = required_input("Seat number (e.g. 2A): ").upper()

                if (
                    len(seat) < 2
                    or not seat[:-1].isdigit()
                    or seat[-1] not in "ABCDEF"
                ):
                    raise ValueError("Invalid seat number.")

                row_number = int(seat[:-1])

                if row_number < 1:
                    raise ValueError("Invalid seat row.")

                seat_position = (
                    (row_number - 1) * 6
                    + "ABCDEF".index(seat[-1]) + 1
                )

                if seat_position > capacity:
                    raise ValueError("Seat exceeds aircraft capacity.")

                seat = f"{row_number}{seat[-1]}"

                cursor.execute("""
                    INSERT INTO Ticket (
                        reservation_id, flight_id, seat
                    )
                    VALUES (?, ?, ?)
                """, (reservation_id, flight_id, seat))

                ticket_id = cursor.lastrowid

                cursor.execute("""
                    UPDATE Reservation
                    SET status = 'Confirmed'
                    WHERE id = ?
                """, (reservation_id,))

                connection.commit()
                print("Ticket issued successfully!")
                print("Ticket ID:", ticket_id)

            elif choice == "4":
                reservation_id = int(input("Reservation ID: "))

                cursor.execute("""
                    DELETE FROM Ticket
                    WHERE reservation_id = ?
                """, (reservation_id,))

                cursor.execute("""
                    UPDATE Reservation
                    SET status = 'Cancelled'
                    WHERE id = ?
                """, (reservation_id,))

                changed = cursor.rowcount
                connection.commit()

                if changed:
                    print("Reservation cancelled successfully.")
                else:
                    print("Reservation not found.")

            elif choice == "5":
                display("""
                    SELECT t.id, p.name,
                           t.flight_id, t.seat
                    FROM Ticket t
                    JOIN Reservation r
                        ON t.reservation_id = r.id
                    JOIN Passenger p
                        ON r.passenger_id = p.id
                    ORDER BY t.id
                """)

            elif choice == "0":
                return

            else:
                print("Invalid choice.")

        except (sqlite3.Error, ValueError) as error:
            connection.rollback()
            print("Error:", error)


# 4. Gate Management
def gate_management():
    while True:
        print("\n===== GATE MANAGEMENT =====")
        print("1. View terminals and gates")
        print("2. View flight gate assignments")
        print("3. Change a flight's gate")
        print("0. Return to main menu")

        choice = input("Enter choice: ")

        try:
            if choice == "1":
                display("""
                    SELECT t.name AS terminal,
                           t.type, g.name AS gate
                    FROM Terminal t
                    JOIN Gate g
                        ON t.name = g.terminal_name
                    ORDER BY t.name, g.name
                """)

            elif choice == "2":
                display("""
                    SELECT id, airline_name, date,
                           departure_time,
                           terminal_name, gate_name
                    FROM Flight
                    ORDER BY date, departure_time
                """)

            elif choice == "3":
                flight_id = int(input("Flight ID: "))

                display("SELECT * FROM Gate")

                terminal = required_input("New terminal: ")
                gate = required_input("New gate: ")

                modify("""
                    UPDATE Flight
                    SET terminal_name = ?, gate_name = ?
                    WHERE id = ?
                """, (terminal, gate, flight_id))

            elif choice == "0":
                return

            else:
                print("Invalid choice.")

        except (sqlite3.Error, ValueError) as error:
            connection.rollback()
            print("Error:", error)


# 5. Reports and Test Queries
def reports():
    query_file = Path(__file__).resolve().parent / "test_queries.sql"

    query_names = [
        "Scheduled Flights",
        "Passenger List and Assigned Seats",
        "Number of Flights per Airline",
        "Delayed and Cancelled Flights",
        "Aircraft Occupancy per Flight"
    ]

    queries = [
        query.strip()
        for query in query_file.read_text(
            encoding="utf-8"
        ).split(";")
        if query.strip()
    ]

    while True:
        print("\n===== REPORTS =====")

        for i, name in enumerate(query_names, 1):
            print(f"{i}. {name}")

        print("0. Return to main menu")

        choice = input("Enter choice: ")

        if choice == "0":
            return

        if choice in ("1", "2", "3", "4", "5"):
            display(queries[int(choice) - 1])
        else:
            print("Invalid choice.")


# Main application menu
def main():
    while True:
        print("\n" + "=" * 45)
        print("    AIRPORT DATABASE MANAGEMENT SYSTEM")
        print("=" * 45)

        print("1. Flight Management")
        print("2. Passenger Management")
        print("3. Reservation and Ticket Management")
        print("4. Gate Management")
        print("5. Reports and Test Queries")
        print("0. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            flight_management()

        elif choice == "2":
            passenger_management()

        elif choice == "3":
            reservation_management()

        elif choice == "4":
            gate_management()

        elif choice == "5":
            reports()

        elif choice == "0":
            print("\nThank you for using the Airport System!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nApplication closed.")
    finally:
        connection.close()
