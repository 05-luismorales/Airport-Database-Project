SELECT
    f.id AS flight_id,
    f.airline_name,
    r.origin,
    r.destination,
    f.date,
    f.departure_time,
    f.terminal_name,
    f.gate_name
FROM Flight f
JOIN Route r ON f.route_id = r.route_id
WHERE f.status = 'Scheduled'
ORDER BY f.date, f.departure_time;


SELECT
    f.id AS flight_id,
    p.name AS passenger_name,
    t.seat,
    r.status AS reservation_status
FROM Passenger p
JOIN Reservation r ON p.id = r.passenger_id
JOIN Flight f ON r.flight_id = f.id
JOIN Ticket t ON r.id = t.reservation_id
WHERE r.status = 'Confirmed'
ORDER BY f.id, t.seat;



SELECT
    a.airline_name,
    COUNT(f.id) AS total_flights
FROM Airline a
LEFT JOIN Flight f
    ON a.airline_name = f.airline_name
GROUP BY a.airline_name
ORDER BY total_flights DESC, a.airline_name;


SELECT
    f.id AS flight_id,
    f.airline_name,
    r.destination,
    f.date,
    f.departure_time,
    f.status
FROM Flight f
JOIN Route r ON f.route_id = r.route_id
WHERE f.status IN ('Delayed', 'Cancelled')
ORDER BY f.date, f.departure_time;



SELECT
    f.id AS flight_id,
    f.airline_name,
    a.model,
    a.capacity,
    COUNT(t.id) AS booked_seats,
    ROUND(
        COUNT(t.id) * 100.0 / a.capacity, 2
    ) AS occupancy_percent
FROM Flight f
JOIN Aircraft a
    ON f.aircraft_serial = a.serial_number
LEFT JOIN Reservation r
    ON f.id = r.flight_id
    AND r.status = 'Confirmed'
LEFT JOIN Ticket t
    ON r.id = t.reservation_id
WHERE f.status <> 'Cancelled'
GROUP BY f.id, f.airline_name, a.model, a.capacity
ORDER BY occupancy_percent DESC, f.id;
