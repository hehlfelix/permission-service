#!/usr/bin/env python3

import psycopg2
import random

# Database connection settings (from application.properties)
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "permission_service",
    "user": "dev",
    "password": "dev"
}

# Word lists for generating random names
PREFIXES = ["GLOBAL", "LOCAL", "REGIONAL", "MASTER", "PRIMARY", "SECONDARY", "TEMP", "MAIN", "SUB", "CORE"]
DOMAINS = ["MATERIAL", "PRODUCT", "CUSTOMER", "VENDOR", "ASSET", "INVENTORY", "ORDER", "SHIPMENT", "INVOICE", "PAYMENT",
           "CONTRACT", "PROJECT", "RESOURCE", "EMPLOYEE", "LOCATION", "WAREHOUSE", "PLANT", "COST", "PROFIT", "BUDGET",
           "ACCOUNT", "LEDGER", "JOURNAL", "BATCH", "SERIAL", "LOT", "UNIT", "CATEGORY", "GROUP", "CLASS"]
SUFFIXES = ["CODE", "ID", "NUMBER", "TYPE", "STATUS", "FLAG", "INDICATOR", "REFERENCE", "KEY", "VALUE",
            "NAME", "DESC", "DATE", "TIME", "AMOUNT", "QUANTITY", "PRICE", "RATE", "FACTOR", "INDEX"]

FIRST_NAMES = ["john", "jane", "mike", "sarah", "david", "emma", "chris", "lisa", "mark", "anna",
               "peter", "maria", "james", "laura", "robert", "susan", "thomas", "karen", "daniel", "nancy",
               "paul", "betty", "steven", "helen", "andrew", "sandra", "joshua", "donna", "kevin", "carol",
               "brian", "ruth", "edward", "sharon", "ronald", "michelle", "timothy", "laura", "jason", "emily"]
LAST_NAMES = ["smith", "johnson", "williams", "brown", "jones", "garcia", "miller", "davis", "rodriguez", "martinez",
              "hernandez", "lopez", "gonzalez", "wilson", "anderson", "thomas", "taylor", "moore", "jackson", "martin",
              "lee", "perez", "thompson", "white", "harris", "sanchez", "clark", "ramirez", "lewis", "robinson",
              "walker", "young", "allen", "king", "wright", "scott", "torres", "nguyen", "hill", "flores"]


def generate_master_data_types(count: int) -> list[str]:
    """Generate unique master data type names like GLOBAL_MATERIAL_CODE"""
    names = set()
    while len(names) < count:
        name = f"{random.choice(PREFIXES)}_{random.choice(DOMAINS)}_{random.choice(SUFFIXES)}"
        names.add(name)
    return list(names)


def generate_usernames(count: int) -> list[str]:
    """Generate unique usernames like john.doe"""
    usernames = set()
    while len(usernames) < count:
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        # Add number suffix if needed to ensure uniqueness
        username = f"{first}.{last}"
        if username in usernames:
            username = f"{first}.{last}{random.randint(1, 999)}"
        usernames.add(username)
    return list(usernames)


def generate_lab_ids(count: int) -> list[str]:
    """Generate unique 4-digit lab IDs like 0025"""
    lab_ids = set()
    while len(lab_ids) < count:
        lab_id = f"{random.randint(0, 9999):04d}"
        lab_ids.add(lab_id)
    return list(lab_ids)


def main():
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    try:
        # Clear existing data
        print("Clearing existing data...")
        cur.execute("TRUNCATE TABLE permission_mappings, users, lab_ids, master_data_types RESTART IDENTITY CASCADE")

        # Generate and insert master data types
        print("Generating 1500 master data types...")
        master_data_types = generate_master_data_types(1500)
        for name in master_data_types:
            cur.execute("INSERT INTO master_data_types (name) VALUES (%s)", (name,))
        conn.commit()

        # Get master data type IDs
        cur.execute("SELECT id FROM master_data_types")
        master_data_type_ids = [row[0] for row in cur.fetchall()]
        print(f"Inserted {len(master_data_type_ids)} master data types")

        # Generate and insert users
        print("Generating 200 users...")
        usernames = generate_usernames(200)
        for username in usernames:
            cur.execute("INSERT INTO users (username) VALUES (%s)", (username,))
        conn.commit()

        # Get user IDs
        cur.execute("SELECT id FROM users")
        user_ids = [row[0] for row in cur.fetchall()]
        print(f"Inserted {len(user_ids)} users")

        # Generate and insert lab IDs
        print("Generating 100 lab IDs...")
        lab_ids = generate_lab_ids(100)
        for lab_id in lab_ids:
            cur.execute("INSERT INTO lab_ids (lab_id) VALUES (%s)", (lab_id,))
        conn.commit()
        print(f"Inserted {len(lab_ids)} lab IDs")

        # Generate permission mappings
        print("Generating permission mappings (10-200 per user)...")
        total_mappings = 0
        for user_id in user_ids:
            num_mappings = random.randint(10, 200)
            # Create unique combinations for this user
            combinations = set()
            while len(combinations) < num_mappings:
                lab_id = random.choice(lab_ids)
                master_data_type_id = random.choice(master_data_type_ids)
                combinations.add((lab_id, master_data_type_id))

            for lab_id, master_data_type_id in combinations:
                permission_level = random.choice(["1", "2"])
                cur.execute(
                    "INSERT INTO permission_mappings (user_id, lab_id, master_data_type_id, permission_level) VALUES (%s, %s, %s, %s)",
                    (user_id, lab_id, master_data_type_id, permission_level)
                )
            total_mappings += len(combinations)

            if user_id % 20 == 0:
                conn.commit()
                print(f"  Processed {user_id}/{len(user_ids)} users...")

        conn.commit()
        print(f"Inserted {total_mappings} permission mappings")

        print("\nDone! Database populated successfully.")
        print(f"  - Master data types: 1500")
        print(f"  - Users: 200")
        print(f"  - Lab IDs: 100")
        print(f"  - Permission mappings: {total_mappings}")

    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
