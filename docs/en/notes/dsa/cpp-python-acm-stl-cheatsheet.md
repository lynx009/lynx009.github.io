---
date:
  created: 2026-11-26
  updated: 2026-11-28
tags:
  - C++
  - Python
  - STL
  - ACM
---

# C++ & Python Competitive Programming Cheat Sheet: ACM Templates & Standard Libraries

A practical reference for coding assessments, technical interviews, and programming contests covering two essentials: universal fast I/O templates for ACM-style problems, and a complete cheat sheet of C++ STL and Python standard library containers, algorithms, and common pitfalls.

## 1. Universal ACM I/O Templates

Online assessments and programming contests (such as ICPC, Codeforces, and CCF CSP) typically use ACM mode, where your program reads directly from `stdin` and writes to `stdout`. Below is one clean, battle-tested template for each language.

### 1.1 C++ Template

```cpp
#include <bits/stdc++.h>
using namespace std;

using ll = long long;
constexpr int MOD = 1e9 + 7;

void solve() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    // Core logic goes here

    cout << n << '\n'; // Always use '\n' instead of endl to avoid flushing overhead
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T = 1;
    // cin >> T; // Uncomment for multiple test cases
    while (T--) {
        solve();
    }
    return 0;
}
```

!!! tip "C++ I/O & Modern Syntax Notes"
    - **Reading until EOF**: Replace the loop in `main` with `while (cin >> n) { ... }`.
    - **Reading full lines with spaces**: When mixing `cin >> n` and `getline`, use `getline(cin >> ws, line)` to safely discard trailing newlines.
    - **`using` / `constexpr` vs. `typedef` / `const`**: In contests, `typedef long long LL;` and `const int MOD = 1e9 + 7;` have identical runtime performance — pick whichever style you prefer.

### 1.2 Python Template

```python
import sys

sys.setrecursionlimit(300000)  # Raise recursion limit for deep DFS / trees (default is 1000)
input = sys.stdin.readline     # Faster drop-in replacement for built-in input()

def solve():
    out = []

    T = 1
    # T = int(input())  # Uncomment for multiple test cases
    for _ in range(T):
        n = int(input())
        arr = list(map(int, input().split()))
        # s = input().strip()  # Read a string without the trailing newline

        # Core logic goes here
        ans = sum(arr)
        out.append(str(ans))

    # Batch output instead of calling print() repeatedly in a loop
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    solve()
```

!!! tip "Avoiding TLE in Python"
    - **Keep logic inside a function**: Local variable lookups (`LOAD_FAST`) inside `solve()` are noticeably faster than module-level globals.
    - **Bulk token parsing for huge inputs**: For `10^5` to `10^6` whitespace-separated tokens, read everything at once via `it = iter(sys.stdin.read().split())` and consume tokens with `int(next(it))`.
    - **Runtime choice**: Prefer **PyPy 3** when available for loop-heavy or DP problems; for tight 1-second limits with heavy constant factors, switching to C++ is the safest choice.

---

## 2. C++ STL & Python Standard Library Reference

### 2.1 Core Data Structures Side by Side

| Data Structure | C++ STL | Python Equivalent | Complexity & Notes |
| :--- | :--- | :--- | :--- |
| Dynamic Array | `vector<T>` | `list` | Amortized `O(1)` push/pop at back, `O(1)` random access |
| Stack (LIFO) | `stack<T>` | `list` (`append` / `pop`) | `O(1)` push and pop |
| Queue (FIFO) | `queue<T>` | `collections.deque` (`append` / `popleft`) | Avoid `list.pop(0)`, which is `O(n)` |
| Deque | `deque<T>` | `collections.deque` | `O(1)` operations on both ends; ideal for monotonic queues |
| Priority Queue / Heap | `priority_queue` (max-heap) | `heapq` (min-heap only) | `O(log n)` push/pop; negate values for a max-heap in Python |
| Hash Set | `unordered_set<T>` | `set` | Amortized `O(1)` lookup, insert, delete |
| Hash Map | `unordered_map<K, V>` | `dict` / `defaultdict` / `Counter` | Amortized `O(1)` lookup, insert, delete |
| Ordered Set (RB-Tree) | `set<T>` / `multiset<T>` | None built-in (use lazy heap or sorted list) | `O(log n)` insert, erase, and binary search |
| Ordered Map (RB-Tree) | `map<K, V>` | None built-in | Keys kept sorted; supports `lower_bound` |

---

### 2.2 C++ STL Reference

With `#include <bits/stdc++.h>`, all of the containers and algorithms below are immediately available.

#### Sequence Containers: `vector` / `string` / `deque` / `list` / `array`

```cpp
// 1. vector (dynamic array)
vector<int> a;
vector<int> b(n, 0);                           // Length n, initialized to 0
vector<vector<int>> g(n, vector<int>(m, 0));   // n x m 2D grid

a.push_back(x);                                // Append to back
a.emplace_back(x);                             // Construct in place at back
a.pop_back();                                  // Remove last element
a.front(); a.back();                           // First / last element
a.size(); a.empty(); a.clear(); a.resize(n);

// 2. string
string s = "abc";
s += "de";                                     // In-place append (avoid s = s + "de")
s.push_back('f'); s.pop_back();
s.substr(pos, len);                            // Substring starting at pos with length len
s.find("bc");                                  // Returns string::npos if not found
to_string(123);                                // Number to string
stoi("123"); stoll("123456789012");            // String to int / long long

// 3. deque (double-ended queue)
deque<int> dq;
dq.push_back(x);  dq.push_front(x);
dq.pop_back();    dq.pop_front();
dq.front();       dq.back();      dq[i];

// 4. list (doubly linked list) & array (fixed-size array)
list<int> li;                                  // O(1) insert/erase anywhere via iterator
array<int, 3> arr = {1, 2, 3};                 // Fixed-size, directly comparable
```

!!! warning "Unsigned Underflow with `vector.size()`"
    `a.size()` returns an unsigned `size_t`. When `a` is empty, `a.size() - 1` underflows to a huge positive number. Cast explicitly as `(int)a.size() - 1` whenever subtracting from a container size.

#### Container Adapters: `stack` / `queue` / `priority_queue`

```cpp
// 1. stack
stack<int> st;
st.push(x); st.pop(); st.top(); st.size(); st.empty();

// 2. queue (essential for BFS)
queue<int> q;
q.push(x); q.pop(); q.front(); q.back(); q.size(); q.empty();

// 3. priority_queue (binary heap)
priority_queue<int> max_pq;                                   // Max-heap by default
priority_queue<int, vector<int>, greater<int>> min_pq;        // Min-heap (Dijkstra / Top-K)

using PII = pair<int, int>;
priority_queue<PII, vector<PII>, greater<PII>> pair_min_pq;   // Min-heap ordered by first, then second

// Custom comparator: returning true means `a` has LOWER priority (sinks below `b`)
auto cmp = [](const PII& a, const PII& b) { return a.second > b.second; }; // Smallest second on top
priority_queue<PII, vector<PII>, decltype(cmp)> cpq(cmp);
```

#### Ordered Associative Containers (Red-Black Tree, `O(log n)`): `set` / `multiset` / `map`

```cpp
// 1. set (sorted unique elements)
set<int> s;
s.insert(x);
s.erase(x);
s.count(x);                   // 0 or 1
s.find(x);                    // Returns s.end() if not found
*s.begin();                   // Minimum element
*s.rbegin();                  // Maximum element
auto it1 = s.lower_bound(x);  // First element >= x
auto it2 = s.upper_bound(x);  // First element > x

// 2. multiset (sorted elements allowing duplicates)
multiset<int> ms;
ms.erase(x);                  // Caution: removes ALL occurrences of x!
auto it = ms.find(x);
if (it != ms.end()) ms.erase(it); // Pass an iterator to remove only ONE occurrence

// 3. map (sorted key-value store)
map<string, int> mp;
mp["a"] = 1;
if (mp.count("a")) { /* exists */ } // Avoid if (mp["a"]), which default-inserts 0!
mp.lower_bound("a");
for (auto& [k, v] : mp) {     // C++17 structured bindings, ascending key order
    // ...
}
```

#### Unordered Containers (Hash Table, Amortized `O(1)`): `unordered_set` / `unordered_map`

```cpp
unordered_set<int> us;
unordered_map<int, int> um;

um.reserve(1 << 16);          // Pre-allocate buckets to avoid rehash overhead
um[k]++;                      // Frequency counting
if (um.count(k)) { /* exists */ }
um.erase(k);
```

#### Utility Types: `pair` / `tuple` / `bitset`

```cpp
// pair & tuple
pair<int, int> p = {1, 2};
auto [x, y] = p;              // Equivalent to p.first, p.second

tuple<int, int, int> tp = {1, 2, 3};
auto [a, b, c] = tp;          // Or get<0>(tp)

// bitset (fixed-size bit array, 64x speedup for bitmask / subset-sum DP)
bitset<1005> bs;              // Size must be a compile-time constant
bs.set(i);                    // Set bit i to 1 (no args sets all bits)
bs.reset(i);                  // Set bit i to 0 (no args clears all bits)
bs.flip();                    // Invert all bits
bs.count();                   // Number of set bits
bs.any(); bs.none();          // Any bit set / all bits zero
bs = (bs << k) | bs;          // Supports &, |, ^, <<, >>
```

#### High-Frequency STL Algorithms (`<algorithm>` & `<numeric>`)

```cpp
// 1. Sorting
sort(a.begin(), a.end());                       // Ascending
sort(a.begin(), a.end(), greater<int>());       // Descending
sort(a.begin(), a.end(), [](const auto& x, const auto& y) {
    return x[0] < y[0];                         // Strict weak ordering (never use <=)
});

// 2. Binary search (requires sorted range)
int i1 = lower_bound(a.begin(), a.end(), x) - a.begin(); // First index with value >= x
int i2 = upper_bound(a.begin(), a.end(), x) - a.begin(); // First index with value > x

// 3. Sort + deduplicate (standard coordinate compression pattern)
sort(a.begin(), a.end());
a.erase(unique(a.begin(), a.end()), a.end());

// 4. Reverse & permutations
reverse(a.begin(), a.end());
do {
    // Iterate through lexicographical permutations (sort first)
} while (next_permutation(a.begin(), a.end()));

// 5. Min/max, sums, filling, and math helpers
int mn = *min_element(a.begin(), a.end());
int mx = *max_element(a.begin(), a.end());
long long total = accumulate(a.begin(), a.end(), 0LL); // Use 0LL to prevent int overflow
iota(a.begin(), a.end(), 0);                           // Fill with 0, 1, ..., n - 1
int g = gcd(12, 18);                                   // C++17 GCD (lcm for LCM)
int ones = __builtin_popcount(x);                      // Set bits in x (popcountll for long long)
```

---

### 2.3 Python Standard Library & High-Frequency APIs

#### 1. Core Containers & Strings

```python
# list (dynamic array / stack)
arr = [0] * n
grid = [[0] * m for _ in range(n)]   # Safe 2D grid initialization
arr.append(x)                        # Push to back O(1)
arr.pop()                            # Pop from back O(1)

# dict / set
seen = set()
seen.add(x)
seen.discard(x)                      # Safe removal (unlike remove(), no KeyError if missing)

mp = {}
val = mp.get(k, 0)                   # Safe lookup with default value

# Efficient string concatenation (strings are immutable; avoid s += ch in loops)
chars = ["a", "b", "c"]
s = "".join(chars)
```

#### 2. `collections` (Queues, Default Dicts, Counters)

```python
from collections import deque, defaultdict, Counter

# deque: BFS queue & monotonic queue
q = deque([start])
q.append(x)        # Push right O(1)
q.appendleft(x)    # Push left O(1)
q.popleft()        # Pop left O(1)
q.pop()            # Pop right O(1)

# defaultdict: adjacency lists & grouping without existence checks
graph = defaultdict(list)
graph[u].append(v)

# Counter: frequency maps & Top-K
cnt = Counter("abracadabra")
cnt.most_common(2) # [('a', 5), ('b', 2)]
```

#### 3. `heapq` (Priority Queue / Heap)

```python
import heapq

# Min-heap (default)
h = []
heapq.heappush(h, x)       # O(log n)
top = h[0]                 # Peek minimum O(1)
mn = heapq.heappop(h)      # Pop minimum O(log n)

nums = [5, 1, 3]
heapq.heapify(nums)        # In-place linear-time heapify O(n)

# Max-heap: store negated values and negate again on pop
max_h = []
heapq.heappush(max_h, -x)
mx = -heapq.heappop(max_h)
```

#### 4. `bisect` (Binary Search on Sorted Lists)

```python
from bisect import bisect_left, bisect_right

# Requires `a` to be sorted in ascending order
i = bisect_left(a, x)   # First index >= x (equivalent to C++ lower_bound)
j = bisect_right(a, x)  # First index > x (equivalent to C++ upper_bound)
```

#### 5. Sorting, `functools`, `math`, and `itertools`

```python
from functools import cache, cmp_to_key
import itertools
import math

# 1. Multi-key sorting (first key ascending, second key descending)
intervals.sort(key=lambda x: (x[0], -x[1]))

# 2. Pairwise custom comparator (e.g., Largest Number problem)
nums_str.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else 1))

# 3. Memoization for top-down DP
@cache
def dfs(i: int, remain: int) -> int:
    if i == n:
        return 0
    return ...
# Call dfs.cache_clear() to free memory across multiple test cases

# 4. Math & iterator helpers
INF = math.inf                   # Infinity
g = math.gcd(12, 18)             # Greatest common divisor (math.lcm for LCM)
r = math.isqrt(10**18)           # Exact integer square root (avoids float precision loss)
prefix = list(itertools.accumulate(arr, initial=0)) # One-liner prefix sums
```

!!! warning "4 Classic Python Coding Interview Pitfalls"
    1. **Shallow-copied 2D lists**: Never write `[[0] * m] * n` — every row references the exact same list object. Always use `[[0] * m for _ in range(n)]`.
    2. **Negative integer division**: Python's `//` rounds toward negative infinity (`-3 // 2 == -2`), unlike truncation toward zero in C++/Java. Use `int(a / b)` when truncating toward zero.
    3. **Mutating outer variables in nested DFS**: Inside a nested helper function (common on LeetCode), declare `nonlocal ans` before reassigning an outer scalar variable.
    4. **Uncomparable objects in heaps**: Pushing `(node.val, node)` into `heapq` raises `TypeError` when two nodes share the same `val`. Push `(node.val, idx, node)` with a unique tie-breaker instead.
