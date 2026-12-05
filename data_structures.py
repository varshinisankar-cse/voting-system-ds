import json


# 1. HASH TABLE (Chaining) - O(1) Average Voter Lookup & Duplicate Prevention
class VoterNode:
    def __init__(self, voter_id, name, has_voted=False):
        self.voter_id = voter_id
        self.name = name
        self.has_voted = has_voted
        self.next = None


class VoterHashTable:
    def __init__(self, size=10):
        self.size = size
        self.buckets = [None] * size

    def _hash(self, key):
        return sum(ord(ch) for ch in key) % self.size

    def insert(self, voter_id, name, has_voted=False):
        idx = self._hash(voter_id)
        curr = self.buckets[idx]
        while curr:
            if curr.voter_id == voter_id:
                return False
            curr = curr.next
        new_node = VoterNode(voter_id, name, has_voted)
        new_node.next = self.buckets[idx]
        self.buckets[idx] = new_node
        return True

    def search(self, voter_id):
        idx = self._hash(voter_id)
        curr = self.buckets[idx]
        while curr:
            if curr.voter_id == voter_id:
                return curr
            curr = curr.next
        return None

    def to_list(self):
        records = []
        for bucket in self.buckets:
            curr = bucket
            while curr:
                records.append({
                    "voter_id": curr.voter_id,
                    "name": curr.name,
                    "has_voted": curr.has_voted,
                })
                curr = curr.next
        return records


# 2. SINGLY LINKED LIST - Dynamic Candidate Ballot
class CandidateNode:
    def __init__(self, cid, name, party, votes=0):
        self.cid = cid
        self.name = name
        self.party = party
        self.votes = votes
        self.next = None


class CandidateLinkedList:
    def __init__(self):
        self.first_node = None

    def add_candidate(self, cid, name, party, votes=0):
        new_node = CandidateNode(cid, name, party, votes)
        if not self.first_node:
            self.first_node = new_node
            return
        curr = self.first_node
        while curr.next:
            curr = curr.next
        curr.next = new_node

    def remove_candidate(self, cid):
        curr = self.first_node
        prev = None
        while curr:
            if curr.cid == cid:
                if prev:
                    prev.next = curr.next
                else:
                    self.first_node = curr.next
                return True
            prev = curr
            curr = curr.next
        return False

    def find_by_id(self, cid):
        curr = self.first_node
        while curr:
            if curr.cid == cid:
                return curr
            curr = curr.next
        return None

    def to_list(self):
        items = []
        curr = self.first_node
        while curr:
            items.append(curr)
            curr = curr.next
        return items

    def to_records(self):
        return [
            {"cid": c.cid, "name": c.name, "party": c.party, "votes": c.votes}
            for c in self.to_list()
        ]


# 3. QUEUE (FIFO) - Voting Booth Verification Line
class QueueNode:
    def __init__(self, voter_id):
        self.voter_id = voter_id
        self.next = None


class VoterQueue:
    def __init__(self):
        self.front = None
        self.rear = None

    def enqueue(self, voter_id):
        new_node = QueueNode(voter_id)
        if not self.rear:
            self.front = self.rear = new_node
            return
        self.rear.next = new_node
        self.rear = new_node

    def dequeue(self):
        if not self.front:
            return None
        val = self.front.voter_id
        self.front = self.front.next
        if not self.front:
            self.rear = None
        return val

    def is_empty(self):
        return self.front is None


# 4. STACK (LIFO) - Tamper-Evident Vote Audit Log & Admin Undo
class AuditStack:
    def __init__(self, items=None):
        self.items = list(items) if items else []

    def push(self, record):
        self.items.append(record)

    def pop(self):
        return self.items.pop() if self.items else None

    def display_top_to_bottom(self):
        if not self.items:
            print("Audit log is empty.")
            return
        for entry in reversed(self.items):
            print(" ->", entry)


# 5. MAX-HEAP - Live Leaderboard & Winner Extraction
class CandidateMaxHeap:
    def __init__(self):
        self.heap = []

    def insert(self, candidate):
        self.heap.append(candidate)
        self._heapify_up(len(self.heap) - 1)

    def extract_max(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        root = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return root

    def _heapify_up(self, i):
        parent = (i - 1) // 2
        if i > 0 and self.heap[i].votes > self.heap[parent].votes:
            self.heap[i], self.heap[parent] = self.heap[parent], self.heap[i]
            self._heapify_up(parent)

    def _heapify_down(self, i):
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2
        if left < len(self.heap) and self.heap[left].votes > self.heap[largest].votes:
            largest = left
        if right < len(self.heap) and self.heap[right].votes > self.heap[largest].votes:
            largest = right
        if largest != i:
            self.heap[i], self.heap[largest] = self.heap[largest], self.heap[i]
            self._heapify_down(largest)


def save_state(filepath, voters, candidates, audit_stack):
    payload = {
        "voters": voters.to_list(),
        "candidates": candidates.to_records(),
        "audit_log": audit_stack.items,
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def load_state(filepath, voters, candidates, audit_stack):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    for v in data.get("voters", []):
        voters.insert(v["voter_id"], v["name"], v.get("has_voted", False))
    for c in data.get("candidates", []):
        candidates.add_candidate(c["cid"], c["name"], c["party"], c.get("votes", 0))
    audit_stack.items = list(data.get("audit_log", []))