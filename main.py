from database import connect, create_tables
from datetime import date

# Asks for a location
def add_bin():
    location = input("Enter bin location: ").strip()
    if location == "":
        print("Location cannot be empty")
        return
    conn = connect()
    cur = conn.cursor()
    cur.execute("INSERT INTO bins (location) VALUES (?)", (location,))
    conn.commit()
    conn.close()
    print("Bin added successfully")

# Shows all bins with their ID, location and fill level
def view_bins():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT bin_id, location, fill_level FROM bins")
    rows = cur.fetchall()
    conn.close()
    if len(rows) == 0:
        print("No bins found")
        return
    print("\nID | Location | Fill Level")
    for row in rows:
        print(row[0], "|", row[1], "|", str(row[2]) + "%")


def update_fill_level():
    view_bins()
    try:
        bin_id = int(input("Enter bin ID: "))
        level = int(input("Enter fill level (0-100): "))
    except ValueError:
        print("Please enter numbers only")
        return
    if level < 0 or level > 100:
        print("Fill level must be between 0 and 100")
        return
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE bins SET fill_level = ? WHERE bin_id = ?", (level, bin_id))
    if cur.rowcount == 0:
        print("Bin not found")
    else:
        print("Fill level updated")
    conn.commit()
    conn.close()


def show_alerts():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT bin_id, location, fill_level FROM bins WHERE fill_level >= 80")
    rows = cur.fetchall()
    conn.close()
    if len(rows) == 0:
        print("No bins need collection")
        return
    print("\n*** ALERT: These bins are almost full ***")
    for row in rows:
        print("Bin", row[0], "|", row[1], "|", str(row[2]) + "%")


def collect_bin():
    view_bins()
    try:
        bin_id = int(input("Enter bin ID to collect: "))
    except ValueError:
        print("Please enter a number only")
        return
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT fill_level FROM bins WHERE bin_id = ?", (bin_id,))
    row = cur.fetchone()
    if row is None:
        print("Bin not found")
        conn.close()
        return
    cur.execute("INSERT INTO collections (bin_id, collected_on) VALUES (?, ?)",
                (bin_id, str(date.today())))
    cur.execute("UPDATE bins SET fill_level = 0 WHERE bin_id = ?", (bin_id,))
    conn.commit()
    conn.close()
    print("Bin", bin_id, "collected. Fill level reset to 0%")


def show_report():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bins")
    total_bins = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM collections")
    total_collections = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM bins WHERE fill_level >= 80")
    full_bins = cur.fetchone()[0]
    cur.execute("""
        SELECT bins.location, COUNT(collections.collection_id) AS times
        FROM bins
        LEFT JOIN collections ON bins.bin_id = collections.bin_id
        GROUP BY bins.bin_id
        ORDER BY times DESC
    """)
    rows = cur.fetchall()
    conn.close()

    print("\n--- Report ---")
    print("Total bins:", total_bins)
    print("Bins almost full (80% or more):", full_bins)
    print("Total collections done:", total_collections)
    print("\nCollections per bin:")
    for row in rows:
        print(row[0], "-", row[1], "times")


def main():
    create_tables()
    while True:
        print("\n--- Smart Waste Management ---")
        print("1. Add bin")
        print("2. View bins")
        print("3. Update fill level")
        print("4. Show alerts")
        print("5. Collect bin")
        print("6. Show report")
        print("7. Exit")
        choice = input("Choose an option (1-7): ")
        if choice == "1":
            add_bin()
        elif choice == "2":
            view_bins()
        elif choice == "3":
            update_fill_level()
        elif choice == "4":
            show_alerts()
        elif choice == "5":
            collect_bin()
        elif choice == "6":
            show_report()
        elif choice == "7":
            print("Thank you!")
            break
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()