PRAGMA foreign_keys = ON;

-- 1. Airline
CREATE TABLE Airline (
    airline_name TEXT PRIMARY KEY NOT NULL,
    country TEXT NOT NULL
);

-- 2. Aircraft
CREATE TABLE Aircraft (
    serial_number TEXT PRIMARY KEY NOT NULL,
    model TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    airline_name TEXT NOT NULL,
    FOREIGN KEY (airline_name)
        REFERENCES Airline(airline_name),
    UNIQUE (serial_number, airline_name)
);

-- 3. Employee
CREATE TABLE Employee (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    airline_name TEXT NOT NULL,
    FOREIGN KEY (airline_name)
        REFERENCES Airline(airline_name)
);

-- 4. Route
CREATE TABLE Route (
    route_id INTEGER PRIMARY KEY,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    CHECK (origin <> destination),
    UNIQUE (origin, destination)
);

-- 5. Terminal
CREATE TABLE Terminal (
    name TEXT PRIMARY KEY NOT NULL,
    type TEXT NOT NULL
);

-- 6. Gate
CREATE TABLE Gate (
    terminal_name TEXT NOT NULL,
    name TEXT NOT NULL,
    PRIMARY KEY (terminal_name, name),
    FOREIGN KEY (terminal_name)
    REFERENCES Terminal(name)
    );

-- 7. Flight
CREATE TABLE Flight (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    arrival_time TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN (
            'Scheduled',
            'Delayed',
            'Cancelled',
            'Departed',
            'Arrived'
        )
    ),
    airline_name TEXT NOT NULL,
    aircraft_serial TEXT NOT NULL,
    route_id INTEGER NOT NULL,
    terminal_name TEXT NOT NULL,
    gate_name TEXT NOT NULL,

    FOREIGN KEY (airline_name)
    REFERENCES Airline(airline_name),

    FOREIGN KEY (aircraft_serial, airline_name)
    REFERENCES Aircraft(serial_number, airline_name),

    FOREIGN KEY (route_id)
    REFERENCES Route(route_id),

    FOREIGN KEY (terminal_name, gate_name)
    REFERENCES Gate(terminal_name, name)
    );

-- 8. Passenger
CREATE TABLE Passenger (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

-- 9. Reservation
CREATE TABLE Reservation (
    id INTEGER PRIMARY KEY,
    flight_id INTEGER NOT NULL,
    passenger_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN (
            'Confirmed',
            'Pending',
            'Cancelled'
        )
    ),

    FOREIGN KEY (flight_id)
    REFERENCES Flight(id),

    FOREIGN KEY (passenger_id)
    REFERENCES Passenger(id),

    UNIQUE (flight_id, passenger_id),
    UNIQUE (id, flight_id)
);

-- 10. Ticket
CREATE TABLE Ticket (
    id INTEGER PRIMARY KEY,
    reservation_id INTEGER NOT NULL UNIQUE,
    flight_id INTEGER NOT NULL,
    seat TEXT NOT NULL,

    FOREIGN KEY (reservation_id, flight_id)
    REFERENCES Reservation(id, flight_id),

    UNIQUE (flight_id, seat)
    );
