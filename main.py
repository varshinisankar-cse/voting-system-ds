from data_structures import (
    VoterHashTable,
    CandidateLinkedList,
    VoterQueue,
    AuditStack,
    CandidateMaxHeap,
)
from db_manager import (
    init_schema_and_seed,
    db_insert_voter,
    db_insert_candidate,
    db_delete_candidate,
    db_record_vote,
)


def main():
    voters = VoterHashTable(size=10)
    candidates = CandidateLinkedList()
    voting_queue = VoterQueue()
    audit_stack = AuditStack()
    admin_undo_stack = AuditStack()

    init_schema_and_seed(voters, candidates, audit_stack)

    while True:
        print("\n=== ONLINE VOTING & ELECTION MANAGEMENT (MYSQL) ===")
        print("1. [Admin] Register Voter")
        print("2. [Admin] Add Candidate")
        print("3. [Admin] Undo Last Added Candidate")
        print("4. [Voter] Join Voting Queue")
        print("5. [Booth] Process Next Voter in Queue")
        print("6. [Results] View Live Standings (Max-Heap)")
        print("7. [Audit] View Cast Vote Log (Stack)")
        print("8. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            vid = input("Voter ID: ").strip().upper()
            name = input("Voter Name: ").strip()
            if not vid or not name:
                print("Voter ID and Name are required.")
                continue
            if voters.insert(vid, name):
                db_insert_voter(vid, name)
                print(f"Registered {name} ({vid}) in MySQL.")
            else:
                print("Error: Voter ID already exists.")

        elif choice == "2":
            cid = input("Candidate ID: ").strip().upper()
            name = input("Candidate Name: ").strip()
            party = input("Party Name: ").strip()
            if not cid or not name or not party:
                print("All candidate fields are required.")
                continue
            if candidates.find_by_id(cid):
                print("Error: Candidate ID already exists.")
                continue
            candidates.add_candidate(cid, name, party)
            admin_undo_stack.push(cid)
            db_insert_candidate(cid, name, party)
            print(f"Candidate {name} ({cid}) saved to MySQL.")

        elif choice == "3":
            last_cid = admin_undo_stack.pop()
            if last_cid is not None and candidates.remove_candidate(last_cid):
                db_delete_candidate(last_cid)
                print(f"Undid addition of Candidate ID {last_cid} and removed from MySQL.")
            else:
                print("Nothing to undo in current session.")

        elif choice == "4":
            vid = input("Enter your Voter ID to join queue: ").strip().upper()
            if vid:
                voting_queue.enqueue(vid)
                print(f"{vid} added to the voting booth queue.")

        elif choice == "5":
            vid = voting_queue.dequeue()
            if not vid:
                print("Voting queue is empty.")
                continue

            voter = voters.search(vid)
            if not voter:
                print(f"REJECTED: Voter ID {vid} not found in registry.")
            elif voter.has_voted:
                print(f"BLOCKED: {voter.name} ({vid}) has already voted!")
            else:
                print(f"\nWelcome, {voter.name}! Official Ballot:")
                for c in candidates.to_list():
                    print(f"  [{c.cid}] {c.name} - {c.party}")

                cid = input("Enter Candidate ID to vote: ").strip().upper()
                chosen = candidates.find_by_id(cid)
                if chosen:
                    chosen.votes += 1
                    voter.has_voted = True
                    entry = f"Voter {vid} voted for {chosen.name} ({chosen.party})"
                    audit_stack.push(entry)
                    db_record_vote(vid, chosen.cid, entry)
                    print("Vote recorded in memory and MySQL!")
                else:
                    print("Invalid Candidate ID. Vote cancelled.")

        elif choice == "6":
            max_heap = CandidateMaxHeap()
            for c in candidates.to_list():
                max_heap.insert(c)

            print("\n--- LIVE ELECTION LEADERBOARD ---")
            rank = 1
            while True:
                top = max_heap.extract_max()
                if not top:
                    break
                print(f"Rank {rank}: {top.name} ({top.party}) -> {top.votes} votes")
                rank += 1

        elif choice == "7":
            print("\n--- VOTE AUDIT TRAIL (Latest First) ---")
            audit_stack.display_top_to_bottom()

        elif choice == "8":
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()