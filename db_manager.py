
import os
import mysql.connector


# ---------------- DATABASE CONFIGURATION ----------------

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": os.getenv("VOTING_DB_PASSWORD", ""),
    "database": "voting_ds",
}


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ---------------- INITIALIZE DATABASE ----------------

def init_schema_and_seed(voters, candidates, audit_stack):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM voters")
        voter_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM candidates")
        candidate_count = cursor.fetchone()[0]

        if voter_count == 0 and candidate_count == 0:

            default_voters = [
                ("V101", "Ananya", False),
                ("V102", "Karthik", False),
                ("V103", "Meera", False),
                ("V104", "Suresh", False),
            ]

            cursor.executemany(
                """
                INSERT IGNORE INTO voters
                (voter_id, name, has_voted)
                VALUES (%s, %s, %s)
                """,
                default_voters
            )

            default_candidates = [
                ("1", "Arjun R", "Progressive Alliance", 0),
                ("2", "Divya S", "United Front", 0),
                ("3", "Rohan K", "Independent", 0),
            ]

            cursor.executemany(
                """
                INSERT IGNORE INTO candidates
                (cid, name, party, votes)
                VALUES (%s, %s, %s, %s)
                """,
                default_candidates
            )

            conn.commit()

    finally:
        cursor.close()
        conn.close()

    load_from_db(voters, candidates, audit_stack)


# ---------------- LOAD DATA FROM DATABASE ----------------

def load_from_db(voters, candidates, audit_stack):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Load voters
        cursor.execute(
            "SELECT voter_id, name, has_voted FROM voters"
        )

        for voter_id, name, has_voted in cursor.fetchall():
            voters.insert(
                voter_id,
                name,
                bool(has_voted)
            )

        # Load candidates
        cursor.execute(
            "SELECT cid, name, party, votes FROM candidates"
        )

        for cid, name, party, votes in cursor.fetchall():
            candidates.add_candidate(
                str(cid),
                name,
                party,
                int(votes)
            )

        # Load audit history
        cursor.execute(
            "SELECT entry FROM audit_log ORDER BY id ASC"
        )

        audit_stack.items = [
            row[0] for row in cursor.fetchall()
        ]

    finally:
        cursor.close()
        conn.close()


# ---------------- INSERT VOTER ----------------

def db_insert_voter(voter_id, name):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO voters
            (voter_id, name, has_voted)
            VALUES (%s, %s, FALSE)
            """,
            (voter_id, name)
        )

        conn.commit()

    finally:
        cursor.close()
        conn.close()


# ---------------- INSERT CANDIDATE ----------------

def db_insert_candidate(cid, name, party):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO candidates
            (cid, name, party, votes)
            VALUES (%s, %s, %s, 0)
            """,
            (str(cid), name, party)
        )

        conn.commit()

    finally:
        cursor.close()
        conn.close()


# ---------------- DELETE CANDIDATE ----------------

def db_delete_candidate(cid):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "DELETE FROM candidates WHERE cid = %s",
            (str(cid),)
        )

        conn.commit()

    finally:
        cursor.close()
        conn.close()


# ---------------- RECORD VOTE ----------------

def db_record_vote(voter_id, cid, audit_entry):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE candidates
            SET votes = votes + 1
            WHERE cid = %s
            """,
            (str(cid),)
        )

        cursor.execute(
            """
            UPDATE voters
            SET has_voted = TRUE
            WHERE voter_id = %s
            """,
            (voter_id,)
        )

        cursor.execute(
            """
            INSERT INTO audit_log (entry)
            VALUES (%s)
            """,
            (audit_entry,)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

