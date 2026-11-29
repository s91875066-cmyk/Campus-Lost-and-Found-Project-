import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILE = os.path.join(BASE_DIR, "campus_lost_found.csv")
TEST_FILE = os.path.join(BASE_DIR, "test_campus_lost_found.csv")

FIELDS = [
    "id", "type", "item", "category", "location",
    "date", "description", "name", "contact", "status"
]


def load_records():
    """Read all records from the CSV file."""
    try:
        with open(FILE, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []


def save_records(records):
    """Write all records back to the CSV file."""
    with open(FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def report_item(item_type, item, category, location, date, description, name, contact):
    """Validate and add a lost/found item."""
    item_type = item_type.strip().title()

    if item_type not in ("Lost", "Found"):
        print("Invalid type. Choose Lost or Found.")
        return False

    values = [item, category, location, date, description, name, contact]
    if any(not str(value).strip() for value in values):
        print("Invalid input. All fields are required.")
        return False

    records = load_records()
    record_id = str(len(records) + 1)

    record = {
        "id": record_id,
        "type": item_type,
        "item": item.strip(),
        "category": category.strip(),
        "location": location.strip(),
        "date": date.strip(),
        "description": description.strip(),
        "name": name.strip(),
        "contact": contact.strip(),
        "status": item_type
    }

    records.append(record)
    save_records(records)
    print(f"Record {record_id} added successfully.")
    return True


def find_match(item, category, location):
    """Find possible matches using a 100-point score."""
    matches = []

    for record in load_records():
        score = 0

        if record["item"].lower() == item.strip().lower():
            score += 40

        if record["category"].lower() == category.strip().lower():
            score += 30

        if record["location"].lower() == location.strip().lower():
            score += 30

        if score >= 70:
            matches.append(record)

    return matches


def search_item(keyword):
    """Search by item name, category or location."""
    keyword = keyword.strip().lower()

    if not keyword:
        return []

    return [
        record
        for record in load_records()
        if keyword in record["item"].lower()
        or keyword in record["category"].lower()
        or keyword in record["location"].lower()
    ]


def claim_item(record_id):
    """Mark a found item as claimed."""
    records = load_records()

    for record in records:
        if record["id"] == str(record_id) and record["type"] == "Found":
            if record["status"] == "Claimed":
                print("Item is already claimed.")
                return False

            record["status"] = "Claimed"
            save_records(records)
            print("Item marked as claimed.")
            return True

    print("Found item not available for claiming.")
    return False


def view_items():
    """Display all stored records."""
    records = load_records()

    if not records:
        print("No records found.")
        return

    print("\n===== ALL LOST & FOUND ITEMS =====")

    for record in records:
        print("----------------------------")
        for key, value in record.items():
            print(f"{key.title()}: {value}")

    print("----------------------------")

def run_tests():
    """Run six automated tests and report Pass/Fail results."""
    global FILE

    original_file = FILE
    FILE = TEST_FILE

    # Start each test run with a clean test file.
    if os.path.exists(TEST_FILE):
        os.remove(TEST_FILE)

    results = []

    def check(test_number, description, condition):
        result = "Pass" if condition else "Fail"
        results.append(condition)
        print(f"Test {test_number}: {description} -> {result}")

    try:
        # Test 1: Report lost item
        test1 = report_item(
            "Lost", "Black Wallet", "Accessories", "Library",
            "2026-10-01", "Black wallet with ID cards",
            "Student A", "98XXXXXX21"
        )
        check(1, "Report lost item", test1)

        # Test 2: Report found item
        test2 = report_item(
            "Found", "Black Wallet", "Accessories", "Library",
            "2026-10-01", "Found near reading area",
            "Student B", "98XXXXXX45"
        )
        check(2, "Report found item", test2)

        # Test 3: Search
        search_results = search_item("wallet")
        check(3, "Search wallet", len(search_results) == 2)

        # Test 4: Find possible matches
        matches = find_match("Black Wallet", "Accessories", "Library")
        check(4, "Find possible match", len(matches) == 2)

        # Test 5: Claim found item
        test5 = claim_item("2")
        records_after_claim = load_records()
        claimed = any(
            r["id"] == "2" and r["status"] == "Claimed"
            for r in records_after_claim
        )
        check(5, "Claim found item", test5 and claimed)

        # Test 6: Reject invalid type
        test6 = not report_item(
            "Missing", "Phone", "Electronics", "Canteen",
            "2026-10-01", "Black phone", "Student C", "98XXXXXX99"
        )
        check(6, "Reject invalid type", test6)

        passed = sum(results)
        print(f"\n{passed}/6 tests passed.")

    finally:
        FILE = original_file


def menu():
    """Provide the interactive menu-driven interface."""
    while True:
        print("\n===== CAMPUS LOST & FOUND =====")
        print("1. Report Lost Item")
        print("2. Report Found Item")
        print("3. Search Item")
        print("4. Find Possible Match")
        print("5. Claim Found Item")
        print("6. View All Items")
        print("7. Run Automated Tests")
        print("8. Exit")

        choice = input("Enter your choice: ").strip()

        if choice in ("1", "2"):
            item_type = "Lost" if choice == "1" else "Found"

            item = input("Item name: ")
            category = input("Category: ")
            location = input("Location: ")
            date = input("Date (YYYY-MM-DD): ")
            description = input("Description: ")
            name = input("Your name: ")
            contact = input("Contact: ")

            report_item(
                item_type, item, category, location,
                date, description, name, contact
            )

        elif choice == "3":
            keyword = input("Enter item, category or location to search: ")
            results = search_item(keyword)

            if results:
                print(f"\n{len(results)} result(s) found:")
                for record in results:
                    print(record)
            else:
                print("No matching records found.")

        elif choice == "4":
            item = input("Item name: ")
            category = input("Category: ")
            location = input("Location: ")

            matches = find_match(item, category, location)

            if matches:
                print(f"\n{len(matches)} possible match(es) found:")
                for record in matches:
                    print(record)
            else:
                print("No possible matches found.")

        elif choice == "5":
            record_id = input("Enter found item ID: ")
            claim_item(record_id)

        elif choice == "6":
            view_items()

        elif choice == "7":
            run_tests()

        elif choice == "8":
            print("Thank you for using Campus Lost & Found.")
            break

        else:
            print("Invalid choice. Please select 1-8.")


if __name__ == "__main__":
    menu()
