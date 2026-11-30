
import sqlite3
from pathlib import Path


project_folder = Path(__file__).resolve().parent

database_file = project_folder / "airport.db"
query_file = project_folder / "test_queries.sql"
output_file = project_folder / "test_results.txt"

if not database_file.exists():
    raise SystemExit("Database file not found.")

connection = sqlite3.connect(database_file)
connection.execute("PRAGMA foreign_keys = ON")
cursor = connection.cursor()

query_names = [
    "Scheduled Flights",
    "Passenger List and Assigned Seats",
    "Number of Flights per Airline",
    "Delayed and Cancelled Flights",
    "Aircraft Occupancy per Flight"
]


sql = query_file.read_text(encoding="utf-8")

queries = [
    query.strip()
    for query in sql.split(";")
    if query.strip()
]

def format_table(columns, rows):
    widths = [len(column) for column in columns]

    for row in rows:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(str(value)))

    header = " | ".join(
        column.ljust(widths[i])
        for i, column in enumerate(columns)
    )

    separator = "-+-".join(
        "-" * width for width in widths
    )

    lines = [header, separator]

    for row in rows:
        lines.append(
            " | ".join(
                str(value).ljust(widths[i])
                for i, value in enumerate(row)
            )
        )

    return "\n".join(lines)

try:
    results = []

    for i, query in enumerate(queries):
        cursor.execute(query)

        columns = [
            column[0] for column in cursor.description
        ]

        rows = cursor.fetchall()

        result = (
            "\n" + "=" * 70 + "\n"
            + f"QUERY {i + 1}: {query_names[i]}\n"
            + "=" * 70 + "\n"
            + format_table(columns, rows)
            + f"\n\nTotal rows returned: {len(rows)}\n"
        )

        results.append(result)

        
        print("\n" + "=" * 70)
        print(f"QUERY {i + 1}: {query_names[i]}")
        print("=" * 70)

        print(format_table(columns, rows[:10]))

        print(f"\nTotal rows returned: {len(rows)}")

        if len(rows) > 10:
            print("Showing first 10 rows.")

    
    output_file.write_text(
        "\n".join(results),
        encoding="utf-8"
    )

    print("\nAll five test queries executed successfully!")
    print("Full results saved to test_results.txt")

finally:
    connection.close()
