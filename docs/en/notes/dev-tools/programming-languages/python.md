---
date:
  created: 2026-11-29
  updated: 2026-12-04
tags:
  - Python
---

# Python

A structured reference covering Python's core syntax and everyday operations, data structures and internals, language mechanisms, CPython runtime and async concurrency, engineering and web practices, plus a cross-language quick reference.

---

## 1. Core Syntax and Everyday Operations

Language-level operations, iteration syntax, function parameters, control flow, and standard library utilities (container-specific APIs and complexities are covered in Section 2).

### 1.1 Loops, Lazy Iterators, and Unpacking

Most built-in iteration helpers in Python 3 return **lazy objects / iterators** without copying the underlying container:

| Operation | Creation | Full Traversal | Extra Space | Notes |
| :--- | :---: | :---: | :---: | :--- |
| `range(start, stop, step)` | `O(1)` | `O(n)` | `O(1)` | Lazy sequence; does not materialize an array |
| `enumerate(a)` | `O(1)` | `O(n)` | `O(1)` | Yields `(index, value)` on demand |
| `reversed(a)` | `O(1)` | `O(n)` | `O(1)` | Reverse iterator (prefer over `O(n)` copy slice `a[::-1]`) |
| `zip(a, b)` | `O(1)` | `O(min(n, m))` | `O(1)` | Pairs by index; stops at shortest without error; `strict=True` (3.10+) raises `ValueError` on mismatch |
| `map(f, a)` / `filter(f, a)` | `O(1)` | `O(n)` | `O(1)` | Like Java Stream: transforms each item with `f` / keeps items where `f(x)` is truthy (lazy) |
| `d.keys()` / `values()` / `items()` | `O(1)` | `O(n)` | `O(1)` | Dynamic dictionary views; no copy |

```python
# Forward traversal with index
for i, v in enumerate(nums):
    ...

# Reverse traversal (all O(1) extra space)
for v in reversed(nums):
    ...
for i in range(len(nums) - 1, -1, -1):          # Reverse with index (recommended)
    v = nums[i]
for i in reversed(range(len(nums))):            # Same as above, less off-by-one risk
    v = nums[i]
for i, v in zip(reversed(range(len(nums))), reversed(nums)):
    ...

# Throwaway variable _ (valid identifier, conventionally means "ignore")
ans, _ = func()
for _ in range(n):
    ...

# Swapping and unpacking
a, b = b, a                             # O(1) swap without a temporary variable
first, *mid, last = [10, 20, 30, 40]    # first=10, mid=[20, 30], last=40 (*mid packs into a new list: O(n) time & space)
```

!!! warning "Two Common Mistakes When Reversing With Indices"
    - `reversed(enumerate(nums))` raises `TypeError` (`enumerate` is not reversible).
    - `enumerate(reversed(nums))` runs without error, but yields indices `0, 1, 2...` forward rather than the original indices.

---

### 1.2 Comprehensions, Generator Expressions, and Initialization

```python
# List / dict / set comprehensions: materialize immediately -> O(n) time, O(n) space
squares = [x * x for x in range(10) if x % 2 == 0]
mapping = {k: v for k, v in pairs}
uniq = {x % 3 for x in nums}
grid = [[0] * m for _ in range(n)]

# Generator expression: () instead of [], evaluated lazily -> O(n) time, O(1) extra space
total = sum(x * x for x in nums)        # ✅ O(1) extra space (same as a plain for loop)
bad = sum([x * x for x in nums])        # ❌ Allocates a temporary list of size n: O(n) space
```

**`[0] * n` vs. `[0 for _ in range(n)]`**

- Both have the same asymptotic complexity: `O(n)` time and `O(n)` space (for the resulting list itself, with no extra temporary buffer).
- For **immutable elements** (`0`, `False`, `None`, `""`): prefer **`[0] * n`** (faster C-level pointer replication).
- For **mutable objects** (`[]`, `set()`, `{}`): **always use a comprehension** `[[] for _ in range(n)]`, never `[[]] * n` (shallow repetition shares the exact same object reference).

---

### 1.3 Function Parameters and `*` / `**` Packing & Unpacking

Parameters before `/` are positional-only (3.8+), parameters after `*` (or `*args`) are keyword-only, and those in between accept both:

```python
# Parameter order rule: positional-only (/) -> standard -> *args -> keyword-only (*) -> **kwargs
def connect(host, /, port=80, *args, timeout=5.0, **kwargs):
    ...

# Calling
connect("127.0.0.1", 8080, timeout=3.0, retry=2)
# connect(host="127.0.0.1")  # ❌ Parameters before '/' cannot be passed by keyword (3.8+)
# connect("127.0.0.1", 8080, 3.0)  # 3.0 goes to *args; raises TypeError if bare '*' is used

# Unpacking calls and container literals
func(*pos_list, **cfg_dict)     # Unpack sequence as positional args, dict as keyword args
merged_list = [0, *a, *b]       # O(len(a) + len(b))
merged_dict = {**d1, **d2}      # Later keys override earlier ones: O(len(d1) + len(d2))
```

| Operator | Target | Receiver (`def` / assignment LHS: packing) | Provider (call / literal: unpacking) |
| :--- | :--- | :--- | :--- |
| **`*`** | Sequences / positional args | `def f(*args)` → `tuple`; `a, *mid = nums` → `list` | `f(*lst)`, `[0, *a, *b]` |
| **`**`** | Dicts / keyword args | `def f(**kwargs)` → `dict` | `f(**d)`, `{**d1, **d2}` |

> Note: Between two numbers, `a ** b` is exponentiation (e.g., `2 ** 10 == 1024`, `10 ** 9 + 7`).

---

### 1.4 Slicing, Concatenation, Strings, and Membership

| Operation | Time Complexity | Extra Space | Notes |
| :--- | :---: | :---: | :--- |
| Negative index `a[-1]` / `a[-k]` | `O(1)` | `O(1)` | Counts from the end |
| Slicing `a[l:r]` / `a[::-1]` / `a[:]` | **`O(k)`** | **`O(k)`** | Copies `k` elements into a new object; out-of-bounds clamps silently; avoid `a[1:]` in recursion (pass an index instead) |
| List concat `a = a + b` | **`O(n + m)`** | **`O(n + m)`** | Allocates and copies both lists; degrades to `O(n²)` in loops |
| In-place list extend `a += b` | **`O(m)`** | `O(1)` (excluding `a`'s growth) | Equivalent to `a.extend(b)`; does not copy existing `a` |
| String concat `s += c` | **`O(len(s) + len(c))`** per step | `O(len(s) + len(c))` | Strings are immutable; `n` loop iterations are worst-case `O(n²)`. Collect into a list and call `"".join(parts)` (`O(total length)`) |
| Repetition `seq * k` | `O(len(seq) * k)` | `O(len(seq) * k)` | e.g. `"ab" * 3 == "ababab"` |
| Membership `x in seq` | Container-dependent | `O(1)` | **`O(n)`** for `list` / `tuple` / `str`; average **`O(1)`** for `set` / `dict` |

```python
# Common string operations and f-strings (format mini-language aligns with C++20 std::format)
f"{name}: {score:.2f}"          # Precision; also f"{7:05d}" zero-pad, f"{10:08b}" binary, f"{10000:,}" grouping
f"{x=}, {len(arr)=}"            # ✨ 3.8+ debug specifier -> "x=10, len(arr)=3"
s.split()                       # Split on arbitrary whitespace and strip empty ends; s.split(",") for exact delimiter
s.strip()                       # Strip leading/trailing whitespace; removeprefix / removesuffix (3.9+) for exact affixes
s.endswith((".py", ".md"))      # startswith / endswith accept a tuple of candidates
s.find("ab")                    # Returns -1 if not found (s.index raises ValueError)
ord("a"), chr(97)               # Character <-> Unicode code point
```

---

### 1.5 Python-Specific Control Flow

```python
# 1. for / while ... else: runs only if the loop completes WITHOUT hitting break
for x in nums:
    if x == target:
        break
else:
    print("Not found")

# 2. with / async with: deterministic resource management (files, locks, HTTP sessions)
with open("data.txt", encoding="utf-8") as f:
    content = f.read()

# 3. try / except / else / finally + exception chaining
try:
    res = parse(raw)
except (ValueError, KeyError) as e:     # Multiple exception types must be parenthesized
    raise RuntimeError("parse failed") from e
else:
    save(res)                           # Runs only when try succeeds without exception
finally:
    cleanup()                           # Always executes

# 4. match ... case structural pattern matching (✨ Python 3.10+)
match event:
    case {"type": "tool_call", "name": name, "args": args}:
        run_tool(name, args)
    case ["quit" | "exit"]:
        stop()
    case _:
        pass
```

---

### 1.6 Common Built-ins, Sorting, and Standard Library Utilities

#### 1. High-Frequency Built-ins and Expressions

| Function / Syntax | Complexity | Notes |
| :--- | :---: | :--- |
| `len(x)` | **`O(1)`** | All built-in/stdlib containers read a cached length field; lazy iterators have no `len()` |
| `any(it)` / `all(it)` | Worst `O(n)` / `O(1)` space | Logical `OR` / `AND` with **short-circuiting**; `any([])` is `False`, `all([])` is `True` |
| `min(...)` / `max(...)` | `O(n)` / `O(1)` space | Accepts multiple args `min(a, b, c)` or an iterable `min(nums, key=..., default=0)` |
| `sum(it, start=0)` | `O(n)` / `O(1)` space | Numeric summation (do not use to concatenate lists or strings) |
| `divmod(a, b)` | `O(1)` | Returns `(a // b, a % b)` in one call |
| `pow(a, b, mod)` | **`O(log b)`** | Built-in modular exponentiation; `pow(a, -1, mod)` (**3.8+**) computes modular inverse |
| `isinstance(x, (int, float))` | `O(1)` | Inheritance-aware type check (3.10+ also accepts `int \| float`) |
| `getattr` / `setattr` / `hasattr` | `O(1)` | Dynamic attribute access by string name |
| `list(it)` / `set(it)` / `tuple(it)` | `O(n)` / `O(n)` space | Takes **0 or 1 iterable** (cannot write `list(5, 6)`; use literals `[5, 6]`, `{5, 6}`) |
| `print(*objs, sep=" ", end="\n", flush=False)` | `O(output)` | `print(*arr)` prints space-separated items; `flush=True` flushes immediately (streaming logs) |
| `0 <= x < n` / `a if c else b` / `:=` | `O(1)` | Chained comparisons (`x` evaluated once), ternary expression, walrus operator `:=` (**3.8+**) |

#### 2. Sorting: `lst.sort()` vs. `sorted()` (Timsort)

Both use **Timsort** (binary insertion sort on small runs + merge sort across runs; stack merge policy upgraded to **Powersort** in Python 3.11+; **stable**):

| Aspect | `lst.sort(key=..., reverse=...)` | `sorted(it, key=..., reverse=...)` |
| :--- | :--- | :--- |
| Target & Return | `list` only; sorts in place and returns `None` | Any iterable; returns a new sorted `list` |
| Time Complexity | Average / Worst **`O(n log n)`**, Best **`O(n)`** (already sorted or strictly reversed) | Same |
| Auxiliary Space | Worst / Average **`O(n)`** (shorter-run merge buffer up to `n/2`), Best **`O(1)`** (already sorted / reversed / tiny input) | At least **`O(n)`** (includes the returned list) |

```python
intervals.sort(key=lambda x: (x[0], -x[1]))   # Multi-key: ascending first, descending second

from functools import cmp_to_key
nums_str.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
```

#### 3. Standard Library Utilities & Modern Type Hints

| Module & API | Added In | Complexity / Purpose |
| :--- | :---: | :--- |
| `math.inf` / `isqrt` / `comb` / `perm` | 3.5 / **3.8** | Infinity, exact integer square root, combinations, permutations |
| `math.gcd(*args)` / `math.lcm(*args)` | **3.9** | Multi-argument GCD / LCM |
| `int.bit_count()` | **3.10** | Population count (number of set `1` bits) |
| `functools.cache` / `partial` / `wraps` | `cache` **3.9** | Unbounded memoization, partial application, metadata preservation in decorators |
| `bisect.bisect_left(a, x, key=...)` | `key=` **3.10** | Binary search in sorted list for first `>= x` (`bisect_right` for `> x`), `O(log n)` |
| `itertools.accumulate` / `pairwise` / `batched` | 3.8 / **3.10** / **3.12** | Prefix sums, sliding adjacent pairs, fixed-size batching (all lazy) |
| `itertools.product` / `permutations` / `combinations` / `chain` / `islice` / `groupby` | Built-in stdlib | Cartesian product, permutations, combinations, chaining, lazy slicing, consecutive grouping |
| `pathlib.Path` / `json.loads` / `json.dumps` | 3.4 / Built-in | Cross-platform paths (`Path("a") / "b.txt"`), JSON serialization |
| Modern Type Hints: `list[int]`, `int \| None`, `def f[T](x: T) -> T:` | **3.9** / **3.10** / **3.12** | Built-in generics, union syntax replacing `Optional`, PEP 695 generics; also `TypedDict`, `Literal`, `Protocol`, `Callable` |
| Deferred annotations (PEP 649/749) & template strings `t"..."` (PEP 750) | **3.14** | Annotations evaluated lazily by default (no need for `from __future__ import annotations`); `t-strings` build safe structured templates |

---

## 2. Core Data Structures and Internals

### 2.1 Overview

| Data Structure | Python Implementation | Underlying Layout | Core Time Complexities | Space |
| :--- | :--- | :--- | :--- | :---: |
| Dynamic Array | `list` | Resizable C pointer array (over-allocated) | Index `O(1)`; tail push/pop amortized `O(1)`; head/mid `O(n)` | `O(n)` |
| Immutable Sequence | `tuple` | Fixed-size C pointer array | Index `O(1)`; hashable when all elements are hashable | `O(n)` |
| Text / Bytes | `str` / `bytes` / `bytearray` | Compact Unicode / byte array | Index `O(1)`; `bytearray` supports in-place write & tail append `O(1)` | `O(n)` |
| Stack (LIFO) | `list` | Dynamic pointer array | `append` / `pop` / `[-1]` all `O(1)` | `O(n)` |
| Deque / Queue | `collections.deque` | Doubly linked list of 64-pointer blocks | Both-ends push/pop & peek `O(1)`; middle index `O(n)` | `O(n)` |
| Heap / Priority Queue | `heapq` (utility module) | Binary heap over a plain `list` | `heapify` `O(n)`; push/pop `O(log n)`; peek `O(1)` | `O(n)` |
| Hash Map | `dict` / `defaultdict` / `Counter` | Compact open-addressing hash table (3.6+) | Insert/lookup/delete amortized `O(1)` (ordered since 3.7) | `O(n)` |
| Ordered Eviction Map | `collections.OrderedDict` | Hash table + doubly linked list | `move_to_end` / `popitem(last=False)` both `O(1)` | `O(n)` |
| Hash Set | `set` / `frozenset` | Single open-addressing hash table (unordered) | Insert/lookup/delete amortized `O(1)` | `O(n)` |
| Structured Records | `@dataclass` / `NamedTuple` / `Pydantic` | Class instance / tuple | Attribute access `O(1)` | `O(fields)` |
| Sorted Set | 3rd-party `sortedcontainers.SortedList` | Chunked sorted lists + index tree | Add/remove/bisect/index treated as `O(log n)` | `O(n)` |

---

### 2.2 Sequences and Bytes: `list`, `tuple`, `str` / `bytes` / `bytearray`

- **`list` internals**: A contiguous array of `PyObject*` pointers (similar to C++ `vector`) using over-allocation (~1.125x growth factor). Tail `append`/`pop` are amortized `O(1)`, while `insert`/`pop(i)` shift subsequent pointers in `O(n)`.
- **`tuple`**: Immutable sequence with lower memory overhead. Its immutability means **slot references and the tuple's length cannot change**, not that contained objects must be immutable (it can hold mutable objects whose internals remain mutable). Because `hash(tuple)` **recursively combines `hash(x)` of every element**, any unhashable object at any nesting depth (e.g., `hash((1, (2, [3])))` recursing to `hash([3])`) raises `TypeError: unhashable type` and prevents using it as a `dict` key or `set` element.
- **`str` / `bytes` / `bytearray`**:
  - `str` is an immutable Unicode character sequence; `bytes` is an immutable byte sequence; convert via `s.encode("utf-8")` and `b.decode("utf-8")`.
  - `bytearray` is a **mutable** byte buffer supporting in-place assignment `ba[i] = 65` and amortized `O(1)` tail append.

```python
a = [1, 2, 3]
a.append(4); a.pop()         # Tail ops, amortized O(1)
a.extend([5, 6])             # In-place extend, O(k)
a.reverse()                  # In-place reverse: O(n) time, O(1) extra space
# O(n) ops: a.insert(i, x), a.pop(i), del a[i], x in a, a.index(x), a.remove(x)

single = (1,)                # Trailing comma required for 1-element tuple
buf = bytearray(b"abc")      # Mutable byte buffer
buf.extend(b"def")
```

---

### 2.3 Stacks, Deques, and Concurrent Queues

- **Single-threaded Stack**: Use `list` directly (`append` / `pop` / `st[-1]` all `O(1)`).
- **Single-threaded Queue / Deque**: Use `collections.deque` (doubly linked blocks of 64 pointers; `O(1)` at both ends, `O(n)` for middle indexing `dq[i]`):
  ```python
  from collections import deque

  q = deque([1, 2], maxlen=5)   # Optional maxlen auto-evicts from the opposite end
  q.append(3); q.appendleft(0)  # Push right / left: O(1)
  q.popleft(); q.pop()          # Pop left / right: O(1) (never use list.pop(0))
  q.rotate(k)                   # Rotate right by k (left if negative): O(k)
  ```
- **Choosing the Right Queue**:
  - Single-threaded → `collections.deque` (fastest, lock-free)
  - Multi-threaded blocking → `queue.Queue` / `queue.PriorityQueue` (thread-safe locks)
  - Async coroutines → `asyncio.Queue` (`await q.put()` / `await q.get()`, not thread-safe)

---

### 2.4 Heap / Priority Queue: `heapq`

`heapq` is a **module of utility functions operating directly on a plain `list`**, not a container class (`import heapq` requires `heapq.heappush`; `from heapq import *` exposes `heappush` directly).

#### 1. Min-Heap APIs (All Python 3 Versions)

| API | Purpose | Time | Extra Space | Notes |
| :--- | :--- | :---: | :---: | :--- |
| `h[0]` | Peek minimum | **`O(1)`** | `O(1)` | Direct index access |
| `heapify(h)` | Build min-heap in place | **`O(n)`** | `O(1)` | Linear bottom-up build, not `O(n log n)` |
| `heappush(h, x)` | Push `x` | `O(log n)` | `O(1)` | — |
| `heappop(h)` | Pop and return minimum | `O(log n)` | `O(1)` | Raises `IndexError` on empty heap |
| `heappushpop(h, x)` | **Push `x`, then pop min** | `O(log n)` | `O(1)` | Faster than separate calls; safe on empty heap (returns `x`) |
| `heapreplace(h, x)` | **Pop min, then push `x`** | `O(log n)` | `O(1)` | Always pops old root; raises `IndexError` on empty heap |
| `nlargest(k, a)` / `nsmallest(k, a)` | Top `k` largest / smallest | **`O(n log k)`** | `O(k)` | Maintains a size-`k` heap; supports `key=` |
| `merge(*iters)` | K-way merge of **sorted** iterables | **`O(K + N + N log K)`** (typically `O(N log K)`) | **`O(K)`** | Lazy iterator; `N` is total elements across all `K` iterables |

??? info "Details on `heapq.merge(*iters)`"
    - **Arguments**: `heapq.merge(a, b, c)`; unpack a list of lists via `heapq.merge(*lists)`; pass `reverse=True` for descending inputs.
    - **Precondition**: Each input iterable must **already be sorted**.
    - **How it works**: Maintains a single heap of size at most `K`, holding one frontier entry `[value, order, next_fn]` per iterable. On each yielded item, it fetches the next element from that iterable in `O(1)` via `next_fn()` and restores the heap with `heapreplace` (`O(log K)`).
    - **Complexity**: Creation is `O(1)`; taking the first `m` items costs `O(K + m log K)`; exhausting all `N` items is strictly `O(K + N + N log K)` (handling empty inputs `N = 0` and single input `K = 1`), simplifying to `O(N log K)` for `K ≥ 2` non-empty inputs, with `O(K)` extra space.

#### 2. Max-Heap APIs (✨ **Added in Python 3.14**)

Python 3.14 (released Oct 2025) introduced 5 public max-heap functions (versions ≤ 3.13 lacked public max-heap APIs, exposing only private `_heapify_max` / `_heappop_max` / `_heapreplace_max` without even `_heappush_max`):
- `heapify_max(h)` (`O(n)`), `heappush_max(h, x)`, `heappop_max(h)`, `heappushpop_max(h, x)`, `heapreplace_max(h, x)` (all `O(log n)`).
- **Portable pattern (≤ 3.13)**: Push negated values `-x`, and negate again when peeking `h[0]` or popping.

??? info "Two-Heap Running Median Template (Portable vs. Python 3.14+)"
    ```python
    import heapq

    # Portable across all Python 3 versions (negate values for max-heap)
    class MedianFinder:
        def __init__(self):
            self.left = []   # Lower half (max-heap via negated values)
            self.right = []  # Upper half (min-heap)

        def addNum(self, num: int) -> None:
            if len(self.left) == len(self.right):
                heapq.heappush(self.left, -heapq.heappushpop(self.right, num))
            else:
                heapq.heappush(self.right, -heapq.heappushpop(self.left, -num))

        def findMedian(self) -> float:
            if len(self.left) > len(self.right):
                return -self.left[0]
            return (-self.left[0] + self.right[0]) / 2
    ```

    ```python
    # Python 3.14+ native max-heap APIs
    from heapq import heappush, heappush_max, heappushpop, heappushpop_max

    class MedianFinder314:
        def __init__(self):
            self.left = []   # Max-heap
            self.right = []  # Min-heap

        def addNum(self, num: int) -> None:
            if len(self.left) == len(self.right):
                heappush_max(self.left, heappushpop(self.right, num))
            else:
                heappush(self.right, heappushpop_max(self.left, num))

        def findMedian(self) -> float:
            if len(self.left) > len(self.right):
                return self.left[0]
            return (self.left[0] + self.right[0]) / 2
    ```

---

### 2.5 Hash Maps: `dict`, `defaultdict`, `Counter`, `OrderedDict`, and `ChainMap`

- **`dict` internals**:
  - **Collision resolution**: Open addressing with pseudo-random probing (`j = (5 * j + 1 + perturb) & mask`, shifting `perturb >>= 5` each step to mix upper hash bits and prevent clustering).
  - **Compact Dict (3.6+ impl, 3.7+ language spec)**: Split into a sparse `indices` table (1–8 bytes per slot) and a dense `entries` array storing `(hash, key, value)` in insertion order — cutting memory by ~20–25% while naturally preserving **insertion order**.
  - **Tombstone deletion (`DUMMY = -2`)**: Deleting a key cannot simply reset an `indices` slot to empty (that would break probe chains for later colliding keys); instead it writes a `DUMMY` marker and releases the entry references. Lookups probe past `DUMMY`, inserts can reuse the `indices` slot (appending the new entry at the end of `entries` to preserve order), and the next resize clears all `DUMMY` markers.
  - **Resizing**: Triggered when load factor (including `DUMMY`) reaches **`2/3`**; new capacity is recalculated from live entries (`>= 3 * used`, rounded to a power of 2).
- Single-key insert/lookup/delete are amortized **`O(1)`** (worst-case `O(n)` under extreme collisions), `O(n)` space.

```python
from collections import defaultdict, Counter, OrderedDict, ChainMap

# 1. dict (ordered 3.7+; merge operators | and |= since 3.9)
d = dict(zip(["a", "b"], [1, 2]))     # Also {}, {"a": 1}, dict(a=1), dict.fromkeys(keys, 0) (never pass [])
d.get(k, 0)                           # Safe lookup (does not mutate d); get / setdefault / pop are positional-only (no default=0!)
d.setdefault(k, []).append(x)         # Insert default if missing and return it
d.update({"b": 20, "c": 3})           # In-place overwrite/insert, returns None (accepts dict, pairs, or kwargs)
d.pop(k, None); d.popitem()           # pop without fallback raises KeyError if missing; popitem pops last inserted (LIFO)
d.copy(); d.clear()                   # copy is shallow O(n); d1 == d2 compares contents ignoring insertion order O(n)
merged = d1 | d2                      # 3.9+ new dict O(n + m); d1 |= d2 in-place O(m)
# Dynamic views d.keys() / values() / items() take O(1) space; d.keys() supports set ops & | - ^; 3.8+ supports reversed(d)

# 2. defaultdict (dict subclass overriding __missing__: missing d[k] calls factory, inserts, and returns it)
graph = defaultdict(list)             # Pass the callable itself, not list()
graph[u].append(v)                    # ⚠️ Check presence with `k in graph`, not `if graph[k]` (get does not trigger __missing__)

# 3. Counter (dict subclass whose __missing__ returns 0 WITHOUT inserting into the dict, unlike defaultdict(int))
cnt = Counter(nums)                   # O(n) time, O(m) space
cnt.most_common(k)                    # Backed by heapq.nlargest: O(m log k)
cnt.update(other)                     # Adds counts (does not overwrite); decrementing to 0 leaves key — use +cnt to prune <= 0
# Supports c1 + c2, c1 - c2 (positive counts only), c1 & c2, c1 | c2 in O(m1 + m2)
cnt.total()                           # ✨ 3.10+ sum of all counts: O(m)
need <= window                        # ✨ 3.10+ multiset inclusion check: O(m)

# 4. OrderedDict (hash table + doubly linked list)
od = OrderedDict()
od.move_to_end(k, last=True)          # O(1) move to tail (last=False for head)
od.popitem(last=False)                # O(1) pop oldest item at head (FIFO)
# 3 differences vs. 3.7+ dict: move_to_end, FIFO popitem(last=False), order-sensitive == (at higher memory cost)

# 5. ChainMap (non-dict zero-copy layered view, O(1) creation)
cfg = ChainMap(cli_args, env_vars, defaults)  # Reads search left-to-right O(layers); writes/deletes mutate only the first dict
```

---

### 2.6 Hash Sets: `set` and `frozenset`

- **Internals (classic gotcha)**: Unlike 3.7+ `dict`, **`set` remains unordered** (backed by a single open-addressing table storing `(hash, key*)` without the two-array compact layout; does not support `reversed`). Collision probing uses **short linear probing (up to 9 slots for CPU cache locality) + pseudo-random probing**, with `dummy` tombstones and resizing around **`3/5` (60%)** load factor.
- `set(...)` / `frozenset(...)` accept **0 or 1 iterable**, and every element must be hashable.
- `set` and `frozenset` interoperate on comparisons (`==`, `!=`, `<`, `<=`, `>`, `>=`) and set ops (`&`, `|`, `-`, `^`); the resulting container type matches the left operand (e.g., `s | fs` returns `set`, `fs | s` returns `frozenset`).

```python
s = set()          # Empty set MUST be set() ({} is an empty dict)
s2 = {1, 2, 3}
s.add(x)           # Amortized O(1)
s.discard(x)       # Remove if present, no error (recommended): amortized O(1)
s.remove(x)        # Remove, raises KeyError if missing: amortized O(1)
x in s             # Amortized O(1)

# Set ops: a & b O(min(|a|, |b|)); a | b O(|a| + |b|);
#          a - b (difference: in a, not b) O(|a|); a ^ b (symmetric diff: union - inter) O(|a| + |b|)
# Set comparisons (all O(1) extra space):
#   a == b / a != b: O(1) if sizes differ, else amortized O(|a|)
#   < / <= / > / >=: inclusion order; incomparable sets (e.g., {1,2,3,4} vs {2,3,-1,0}) all return False;
#                    O(|a|) for a <= b / a < b, O(|b|) for a >= b / a > b
fs = frozenset([1, 2])   # Immutable, hashable set
```

!!! note "Hashability Rules for Dict Keys and Set / Frozenset Elements"
    - **Hashable objects only**: All built-in and stdlib mutable containers (`list`, `dict`, `set`, `bytearray`, `deque`, etc.) explicitly disable hashing (`__hash__ = None`); calling `hash(...)` raises `TypeError: unhashable type`, so they cannot be `dict` keys or `set` / `frozenset` elements.
    - **The only mutable exception**: Hashable custom class instances (hashed by identity `id()` by default, unaffected by attribute mutations).
    - **Overriding `__eq__` without `__hash__`**: Python automatically sets `__hash__ = None` (making instances unhashable) to prevent violating `a == b ⇒ hash(a) == hash(b)`, which would silently break hash lookups and deduplication.

---

### 2.7 Structured Data Containers and Balanced-Tree Alternatives

#### 1. `@dataclass`, `NamedTuple`, and `StrEnum`

```python
from dataclasses import dataclass, field
from enum import StrEnum
from typing import NamedTuple

# @dataclass (3.7+; slots=True and kw_only=True in 3.10+): generates __init__/__repr__/__eq__
@dataclass(slots=True)
class ToolResult:
    name: str
    ok: bool = True
    items: list[str] = field(default_factory=list)   # Use default_factory for mutable defaults

# NamedTuple: lightweight, immutable, hashable, supports index and attribute access
class Point(NamedTuple):
    x: int
    y: int

# StrEnum (✨ 3.11+): enum values are also str instances (seamless JSON serialization)
class Role(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
```

> `dataclass` eliminates boilerplate without runtime type validation; for runtime validation and JSON Schema generation, use **Pydantic v2** (see `5.2`).

#### 2. Sorted Set / Balanced-Tree Alternatives

Python's standard library has no red-black tree (`TreeSet` / `TreeMap` / `std::set`):
- **`bisect` + sorted `list`**: `O(log n)` lookup, but `insort` is `O(n)` due to array shifting.
- **Heap + Lazy Deletion**: Track pending deletions in a hash map and skip deleted tops on pop — amortized `O(log n)` using only the stdlib.
- **`sortedcontainers.SortedList`** (third-party): `add`, `remove`, `discard`, `bisect_left`, and positional indexing `sl[i]` are treated as **`O(log n)`**, `len(sl)` is `O(1)`, space `O(n)`.

---

## 3. Core Language Mechanisms

### 3.1 Scope Resolution (LEGB), Closures, and `nonlocal`

1. **LEGB lookup order** (innermost to outermost):
   **L (Local)** current function → **E (Enclosing)** enclosing nested functions → **G (Global)** module top-level → **B (Built-in)** built-in namespace (`len`, `int`, `Exception`).
2. **No block scope (`for` / `if` / `while` / `with` / `try`)**:
   - Only **`def`, `class`, modules, and comprehensions `[...]`** create a new scope in Python.
   - **Silent shadowing**: `for k, v in cnt.items():` overwrites an outer parameter named `k`.
   - **`UnboundLocalError`**: `if / elif / else` and `try / except / finally` share the same function frame. Any assignment `x = ...` anywhere in the function allocates a local slot at compile time; reading `x` on a path that skipped the assignment raises `UnboundLocalError` (exception: `except Exception as e:` deletes `e` when exiting the `except` block).
3. **`global` vs. `nonlocal` (rebinding rule)**:
   - `global x` binds to module scope; `nonlocal x` binds to the nearest enclosing function scope.
   - **Core rule**: Binding a bare variable name via `=`, `+=`, `-=` (including `lst += [3]`) inside a nested function makes it a local variable — read-modify-write raises `UnboundLocalError` unless **`nonlocal x`** is declared. Mutating an object in place (`lst.append(1)`, `lst[0] = 9`, `d[k] = v`, `self.ans += 1`) needs **no `nonlocal`**.
4. **Closures and late binding in loops**:
   - Captured free variables live in `cell` objects attached to the inner function's `__closure__` attribute after the outer function returns.
   - **Late binding pitfall**: Lambdas created inside a loop share the same loop variable binding:
     ```python
     funcs = [lambda: i for i in range(3)]          # ❌ All return 2
     funcs = [lambda i=i: i for i in range(3)]      # ✅ Bind current value via default arg -> 0, 1, 2
     ```

---

### 3.2 Object-Oriented Programming and Dunder Methods

#### 1. `self`, Class Attributes, and Instance Attributes

- **Explicit `self.`**: Always access attributes via `self.x`; omitting `self.` creates a local on write and raises `NameError` on read.
- **Class vs. instance attributes**: Variables defined in the `class` body (outside `__init__`) are **class attributes** (`static`) shared across all instances — mutable values leak state across sequential instances. Initialize instance state via `self.x = ...` in `__init__` (or dynamically in methods).

#### 2. Lifecycle and Core Dunder Methods

| Mechanism | Purpose and Key Details |
| :--- | :--- |
| `__new__(cls, *args, **kwargs)` | **Allocates and returns the instance** (runs before `__init__`); used for singletons or subclassing immutable built-ins (`int`, `str`, `tuple`) |
| `__init__(self, *args, **kwargs)` | **Initializes an already-allocated instance** (must return `None`) |
| `__slots__ = ("x", "y")` | Disables per-instance `__dict__`, drastically reducing memory footprint for many small objects and disallowing arbitrary dynamic attributes |
| `__call__(self, *args, **kwargs)` | Makes instances callable like functions `obj(...)` |
| `__repr__` vs. `__str__` | `__repr__` targets developers/debugging; `__str__` targets end-user display (falls back to `__repr__`) |
| `__eq__` and `__hash__` | Overriding `__eq__` automatically sets `__hash__ = None`; implement `__hash__` too to preserve `a == b ⇒ hash(a) == hash(b)` |
| `@property` | Exposes methods as managed attributes (paired with `@x.setter` for validation), analogous to Java getters/setters |
| `_x` vs. `__x` visibility | Python has no true `private`: single `_x` is internal-by-convention; double `__x` triggers **name mangling** to `_ClassName__x` to prevent subclass collisions |

#### 3. Methods, MRO, and Interfaces

- **Instance method** (`self`), **`@classmethod`** (bound to `cls`, ideal for polymorphic factories like `User.from_json`), **`@staticmethod`** (unbound utility).
- **MRO (C3 Linearization)**: Guarantees subclasses precede base classes and preserves declaration order (`Cls.__mro__`). `super()` delegates to the **next class in the runtime instance's MRO**, ensuring shared diamond base classes initialize only once.
- **Abstractions**: Use `abc.ABC` + `@abstractmethod` for nominal inheritance contracts, or `typing.Protocol` for structural typing (static duck typing).
- **Metaclasses (`metaclass`)**: Because everything is an object, classes themselves are instances of a metaclass (default `type`). Subclassing `type` and overriding `__new__` / `__init__` intercepts and customizes class creation (used under the hood by Pydantic and ORMs to inspect fields and register models).

??? info "Thread-Safe `__new__` Singleton and MRO Example"
    ```python
    import threading

    class Singleton:
        _instance = None
        _lock = threading.Lock()

        def __new__(cls, *args, **kwargs):
            if cls._instance is None:
                with cls._lock:
                    if cls._instance is None:
                        cls._instance = super().__new__(cls)
            return cls._instance

    # Diamond inheritance MRO: D -> B -> C -> A -> object
    class A: ...
    class B(A): ...
    class C(A): ...
    class D(B, C): ...
    print(D.__mro__)
    ```

---

### 3.3 Decorators, Iterators (`yield`), and Context Managers

#### 1. Decorators

- **Essence**: **Closure + higher-order function** (`@dec` above `def f` equals `f = dec(f)`).
- **Always apply `@functools.wraps(func)`**: Preserves `__name__`, `__doc__`, `__annotations__`, and `__wrapped__` (critical for FastAPI signature inspection and tracebacks).
- **Class decorators & stacking order**: Classes implementing `__call__` can act as stateful decorators; stacked decorators **wrap bottom-up and execute top-down** (`@d1` above `@d2` equals `f = d1(d2(f))`).

??? info "Parameterized Async Retry Decorator Template"
    ```python
    import asyncio
    from functools import wraps

    def async_retry(max_retries: int = 3, delay: float = 0.5):
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                for attempt in range(1, max_retries + 1):
                    try:
                        return await func(*args, **kwargs)
                    except Exception:
                        if attempt == max_retries:
                            raise
                        await asyncio.sleep(delay * attempt)
            return wrapper
        return decorator
    ```

#### 2. Iterator Protocol and Generators (`yield`)

- **Iterable**: Implements `__iter__()` returning a fresh iterator (re-iterable).
- **Iterator**: Implements `__iter__()` (returns `self`) and `__next__()` (raises `StopIteration` when exhausted); single-pass.
- **Generator**: Any function with `yield`. Calling it returns a generator object that pauses at each `yield`, preserving locals and instruction pointer until the next `next()`; `yield from sub_gen` delegates directly to sub-generators. Async equivalents are `__aiter__` / `__anext__` and `async def ... yield` consumed with `async for`.
- **Essence of lazy production**: Incremental algorithm + saved state (custom iterator class or `yield` as compiler-generated state-machine sugar).

#### 3. Context Managers (`with` / `async with`)

- **Class protocol**: Sync `__enter__` / `__exit__(exc_type, exc_val, exc_tb)` (returning `True` suppresses the exception); async `__aenter__` / `__aexit__`.
- **Function shorthand (most common)**: `@contextlib.contextmanager` / `@contextlib.asynccontextmanager` with `try ... yield ... finally`:
  ```python
  from contextlib import asynccontextmanager

  @asynccontextmanager
  async def managed_client():
      client = AsyncClient()
      try:
          yield client          # Hand resource to the async with block
      finally:
          await client.aclose() # Guaranteed cleanup even on exceptions
  ```

---

### 3.4 Parameter Passing, Mutable Defaults, and Shallow vs. Deep Copy

- **Pass-by-Object-Reference**: Arguments pass copies of object references — mutating a mutable argument affects the caller, while **rebinding `arg = ...` does not**.
- **Mutable default argument pitfall**: `def f(x, path=[]):` evaluates `[]` **once at `def` time**; subsequent calls without `path` share state. Default to `None` and initialize inside: `if path is None: path = []`.
- **Shallow copy vs. deep copy**:

| Mechanism | Behavior | Common Pitfalls & Notes |
| :--- | :--- | :--- |
| Assignment `b = a` / `a = b = []` | Copies reference only | Both names alias the same object (`id(a) == id(b)`) |
| Shallow copy `copy.copy(a)` / `a[:]` / `a.copy()` | New outer container; nested items remain shared | Never use `[[0] * m] * n` (use comprehension); copy backtracking paths via `res.append(path[:])` |
| Deep copy `copy.deepcopy(a)` | Recursively duplicates all nested mutable objects | Uses an internal **`memo` dict** (`id(obj) -> copy`) to prevent infinite recursion on cyclic graphs |

---

## 4. Runtime Internals: CPython, Memory, GIL, and Concurrency

### 4.1 CPython Execution Model and Bytecode

- **Language spec vs. runtime**: Python is a language specification; the default implementation is **CPython** (written in C). Notable alternatives include **PyPy** (tracing JIT, fast pure-Python loops, partial C-extension compatibility) and **Cython** (compiles to C extensions).
- **Execution pipeline (analogous to JVM)**:
  ```text
  .py source ──▶ Lexer/Parser ──▶ AST ──▶ Compiler to Bytecode (PyCodeObject, cached in __pycache__/*.pyc)
                                                     │
                                                     ▼
                                 CPython VM (PVM, stack-based eval loop) executes bytecode
  ```
  - `.pyc` files only cache compiled bytecode to speed up module imports — they do **not** speed up runtime execution. Inspect bytecode with `dis.dis(func)`.
- **Bytecode and object-model takeaways**:
  - **`LOAD_FAST` vs. `LOAD_GLOBAL`**: Function locals use indexed array slots (`LOAD_FAST`), whereas module globals perform dict lookups (`LOAD_GLOBAL`) — keeping hot loops inside functions is measurably faster. Closure variables use `LOAD_DEREF` via `cell` objects.
  - **Compile-time local binding**: Any bare-name assignment (`STORE_FAST`) inside a function marks that variable local at compile time (explaining `UnboundLocalError` without `nonlocal`).
  - **Everything is a `PyObject` (dynamically & strongly typed)**: Variable names are untyped reference labels bound at runtime (can rebind to any type), while objects enforce strict types with no implicit coercion (`"a" + 1` raises `TypeError`, unlike weakly typed JS). Every object header carries `ob_refcnt` and `ob_type`, so even a plain 64-bit `int` takes at least **28 bytes**.
- **Modern CPython performance evolution**:
  - **Python 3.11+ (PEP 659 Adaptive Specializing Interpreter)**: Observes hot bytecode types at runtime and rewrites generic instructions into specialized forms (e.g., `BINARY_OP_ADD_INT`);
  - **Python 3.13 / 3.14 (PEP 744 Copy-and-Patch JIT)**: Experimental built-in JIT compiling hot micro-op traces to native machine code.

---

### 4.2 Memory Management, Garbage Collection, and Profiling

#### 1. Three-Layer GC and Allocator Optimizations

1. **Reference Counting (Primary)**: Every `PyObject` tracks `ob_refcnt`; memory is freed **immediately** when the count hits `0` (predictable, no stop-the-world pauses, but **cannot reclaim reference cycles** such as `a.ref = b; b.ref = a`).
2. **Mark-and-Sweep**: Periodically inspects tracked **container objects** (`list`, `dict`, `set`, custom instances) to detect and collect unreachable cyclic islands.
3. **Generational GC**: Organizes containers into **generations 0, 1, and 2** based on the weak generational hypothesis; survivors promote to older generations scanned far less frequently.
4. **CPython allocator optimizations & weak references**:
   - **Small-object allocator (`pymalloc`)**: Allocations `≤ 512B` use dedicated Arena/Pool/Block caches to reduce OS `malloc`/`free` overhead and fragmentation;
   - **Small-int cache & string interning**: Integers `[-5, 256]` are pre-allocated and shared globally; identifier-like short strings are interned to save memory and accelerate equality checks;
   - **Weak references (`weakref`)**: Reference objects without incrementing `ob_refcnt` (e.g., `WeakValueDictionary` caches to prevent leaks).

#### 2. Memory Leaks and Diagnostics

- **Common leak sources**: Unbounded global caches / `@cache` without `maxsize`, unclosed async HTTP sessions / file handles, long-lived containers retaining references to large temporary objects.
- **Tools**: **`tracemalloc`** (stdlib snapshot diffing by line number), `gc.get_objects()`, `objgraph` for memory; **`cProfile`** and **`py-spy`** (low-overhead sampling flamegraphs on live processes) for CPU.

---

### 4.3 GIL and Concurrency Model Selection

#### 1. What Is the GIL and Why Does It Exist?

- **GIL (Global Interpreter Lock)** is a CPython mutex ensuring **only one thread executes Python bytecode at a time per process**.
- **Why it exists**: Protects non-thread-safe **reference counting** without fine-grained lock overhead and simplifies C-extension integration.
- **When it is released**: Threads **release the GIL** during blocking **I/O syscalls** (network, disk, DB, `time.sleep`) and inside GIL-releasing C extensions (NumPy / PyTorch kernels). Pure Python CPU loops contend on the GIL (switching every ~5 ms) and cannot scale across cores.
- **Why threads still need locks despite the GIL**: The GIL protects only **individual bytecode instructions** and CPython internals, **not compound user operations**. For example, `count += 1` compiles into multiple bytecodes (`LOAD → BINARY_OP → STORE`); a thread switch between instructions causes race conditions and lost updates, so shared mutable state still requires `threading.Lock`.
- **Modern evolution**: **Python 3.13** (PEP 703) added an **experimental free-threaded (no-GIL) build**; **Python 3.14** (PEP 779) promoted it to an **officially supported optional build** (using **biased reference counting + per-object locks**; ~5–10% single-thread overhead, enabling true multi-core Python threads and multiple independent `asyncio` loops across OS threads; default builds still keep the GIL).

#### 2. Multiprocessing vs. Multithreading vs. `asyncio`

| Aspect | Multiprocessing (`multiprocessing`) | Multithreading (`threading`) | Async Coroutines (`asyncio`) |
| :--- | :--- | :--- | :--- |
| **GIL Impact** | None (separate GIL per process; true multi-core parallelism) | Bound by GIL for CPU; releases GIL on I/O | Single-threaded event loop (no lock contention) |
| **Overhead** | High (OS process switch, isolated memory, IPC serialization) | Medium (OS threads, multi-MB stack per thread) | **Minimal** (cooperative user-space switching; tens of thousands of concurrent tasks) |
| **State Sharing** | Explicit IPC (`Queue` / `Pipe` / shared memory) | Shared memory (needs locks) | Shared memory (switches only at `await` points) |
| **Best Fit** | **CPU-bound** workloads | Moderate **I/O-bound** workloads using synchronous libraries | **High-concurrency I/O-bound** workloads (HTTP APIs, DB/vector queries, streaming) |

> **`multiprocessing` `fork` vs. `spawn` pitfall**: Linux defaults to `fork` (fast via copy-on-write), but calling `fork` after spawning threads or initializing CUDA / gRPC / an event loop easily causes **deadlocks** in child processes. Multi-threaded, async, or GPU services should explicitly use `spawn` (`multiprocessing.set_start_method("spawn")`, already default on macOS and Windows).

---

### 4.4 Asynchronous Programming with `asyncio`

#### 1. Core Objects and Primitives

- **`Coroutine` vs. `Future` vs. `Task`**:
  - `Coroutine`: Object returned by calling `async def`; suspendable, but **does not schedule itself**;
  - `Future`: Low-level placeholder representing an eventual async result (callback target);
  - `Task`: Subclass of `Future` wrapping a `Coroutine` and scheduling it on the **Event Loop** (backed by OS `epoll` / `kqueue`).
- **Concurrency primitives**:
  - `asyncio.create_task(coro)`: Schedules a coroutine concurrently in the background.
  - `asyncio.gather(*coros, return_exceptions=False)`: Runs coroutines concurrently and returns results in input order.
  - **`asyncio.TaskGroup()`** (✨ **3.11+ structured concurrency**): If any child task raises, all sibling tasks are automatically cancelled and errors surface as an `ExceptionGroup`, preventing orphan tasks.
  - **`asyncio.as_completed` / `asyncio.wait(..., return_when=FIRST_COMPLETED)`**: Process tasks as they finish or race multiple calls (first response wins).
  - **`asyncio.Semaphore(n)`** / **`asyncio.Lock()`**: Bounds maximum concurrency and synchronizes coroutines (**never use `threading.Lock` inside a coroutine** — it can deadlock the single-threaded event loop).
  - **`asyncio.wait_for(coro, timeout)`** / **`asyncio.timeout(sec)`** (✨ **3.11+**): Cancels slow operations and raises `TimeoutError`.
  - **`contextvars.ContextVar`** (3.7+): **Coroutine-safe context storage** (async counterpart to Java `ThreadLocal`). Concurrent coroutines share one thread, so `threading.local()` leaks across tasks — always use `ContextVar` for `trace_id` or request-scoped metadata.

#### 2. Critical `asyncio` Pitfalls and Debugging

1. **Blocking the Event Loop**: Calling synchronous blocking code (`requests.get`, `time.sleep`, sync DB drivers, heavy CPU loops) inside `async def` **freezes every coroutine on the loop**.
   - Fix: Prefer native async libraries (`httpx.AsyncClient`, `asyncio.sleep`). Offload unavoidable **blocking I/O** via **`await asyncio.to_thread(sync_fn, *args)`** (✨ **3.9+**), and offload **heavy CPU work** (which still contends on the GIL in threads) via **`await asyncio.get_running_loop().run_in_executor(ProcessPoolExecutor(), cpu_fn, arg)`**.
   - **Debugging stalls**: Enable **`PYTHONASYNCIODEBUG=1`** (or `loop.set_debug(True)`) to log callbacks blocking longer than `100ms`, combined with `py-spy` sampling flamegraphs.
2. **Dropping `create_task` references**: The event loop holds only a weak reference to tasks; store strong references (e.g., in a `set` with `task.add_done_callback(tasks.discard)`) so unfinished tasks are not garbage-collected mid-flight.
3. **Swallowing `CancelledError`**: Since Python 3.8, `CancelledError` inherits from `BaseException`. If caught for cleanup, **always re-raise it** so cancellation and timeouts propagate properly.

??? info "Async Template: Concurrency Limiting, Timeouts, `TaskGroup`, and SSE Async Generator"
    ```python
    import asyncio
    from collections.abc import AsyncIterator

    sem = asyncio.Semaphore(5)

    async def fetch_one(url: str) -> str:
        async with sem:
            async with asyncio.timeout(10):                    # 3.11+ timeout context
                return await asyncio.to_thread(sync_call, url) # Offload blocking I/O

    async def fetch_all(urls: list[str]) -> list[str]:
        tasks: list[asyncio.Task[str]] = []
        async with asyncio.TaskGroup() as tg:                  # 3.11+ structured concurrency
            for u in urls:
                tasks.append(tg.create_task(fetch_one(u)))
        return [t.result() for t in tasks]

    # Async generator for streaming / SSE output
    async def token_stream() -> AsyncIterator[str]:
        for chunk in ["Hello", " ", "World"]:
            await asyncio.sleep(0.05)
            yield f"data: {chunk}\n\n"
    ```

---

## 5. Engineering Ecosystem and Async Web Practices

### 5.1 Module Imports, Subprocess Safety, and Modern Tooling

- **Import resolution**: `sys.modules` cache (loaded once per process, natural singleton) → built-in modules → `sys.path`.
- **Breaking circular imports**: (1) extract shared definitions into a third module; (2) defer the import inside a function; (3) guard type-only imports under `if TYPE_CHECKING:` (lazy by default in 3.14; pair with `from __future__ import annotations` on older versions).
- **Entry guard**: `if __name__ == "__main__":` executes only when run directly as a script.
- **Subprocess execution and safety**:
  - Sync: `subprocess.run(["python", script], capture_output=True, text=True, timeout=10, check=True)`
  - Async: `await asyncio.create_subprocess_exec("python", script, stdout=PIPE, stderr=PIPE)`
  - **Safety rule**: Pass argument **lists** with `shell=False` (default) to prevent shell injection, and always specify a `timeout`.
- **Modern toolchain**: `pyproject.toml` + `uv` (environments & lockfiles) + `ruff` (format/lint) + `mypy` / `pyright` (static type checking).

---

### 5.2 Pydantic v2 Validation and Serialization

- **Role & performance**: Unlike `@dataclass` (boilerplate reduction only), Pydantic v2 rewrote its core engine in **Rust (`pydantic-core`)**, achieving 5x–50x speedups with runtime type validation, coercion, and JSON Schema generation.
- **Key v2 APIs (changed from v1)**:
  - `model.model_dump()` / `model.model_dump_json()` (replaces v1 `.dict()` / `.json()`)
  - `Model.model_validate(data)` / `Model.model_validate_json(s)` (replaces v1 `.parse_obj()` / `.parse_raw()`)
  - `Model.model_json_schema()` (replaces v1 `.schema()`, exporting standard JSON Schema for structured outputs & API contracts)
  - `TypeAdapter(list[Item]).validate_python(raw)` for validating arbitrary non-`BaseModel` types.
- **Validators & aliases**: `@field_validator`, `@model_validator(mode="before" | "after" | "wrap")`; `Field(alias="userId")` with `model_config = ConfigDict(populate_by_name=True)`.

---

### 5.3 FastAPI and Async Deployment

#### 1. WSGI vs. ASGI and the Three-Layer Stack

| Aspect | WSGI (Flask / Classic Django) | ASGI (FastAPI / Starlette) |
| :--- | :--- | :--- |
| **Execution Model** | Synchronous blocking (1 request ties up 1 thread/process) | Native `async`/`await` event loop (switches away immediately on I/O) |
| **Long-Lived & Streaming** | Quickly exhausts thread pools | Native support for **SSE**, **WebSockets**, and streaming responses |

- **Uvicorn → Starlette → FastAPI**:
  - **Uvicorn**: ASGI server handling raw sockets and HTTP/WebSocket parsing (often with `uvloop` + `httptools`);
  - **Starlette**: Lightweight ASGI web toolkit providing routing, middleware, WebSockets, `StreamingResponse`, and `BackgroundTasks`;
  - **FastAPI**: Built on Starlette, deeply integrating **Pydantic** and **Type Hints** for request validation, dependency injection, and OpenAPI docs.

#### 2. FastAPI Essentials and Production Topology

- **Route execution model (frequent gotcha)**:
  - **`async def` endpoints**: Run directly on the main event loop — **never place blocking I/O inside them**.
  - **Plain `def` endpoints**: Automatically offloaded by FastAPI to an internal AnyIO thread pool so synchronous SDKs do not block the loop.
- **Dependency injection (`Depends` & `yield`)**: Resolves dependency trees recursively and caches per request (`use_cache=True`); `yield` dependencies run setup before `yield` and guaranteed `finally` teardown **after the response is sent**; register centralized handlers with `@app.exception_handler(...)`.
- **SSE streaming & client-disconnect cleanup**: Pair `StreamingResponse(async_gen(), media_type="text/event-stream")`; wrap the async generator in `try ... yield ... finally:` (handling `asyncio.CancelledError` or checking `await request.is_disconnected()`) to immediately cancel upstream requests when clients disconnect.
- **Connection pool reuse (`lifespan`)**: Avoid creating a fresh `async with httpx.AsyncClient():` per request (causes repeated TCP/TLS handshakes and FD exhaustion); instantiate and share a global `AsyncClient` inside FastAPI's **`lifespan`** context and close cleanly on shutdown.
- **Standard production architecture**:
  ```text
  Client ──▶ Nginx (reverse proxy / TLS / set proxy_buffering off; for SSE)
                │
                ▼
         Gunicorn Master (multi-process manager utilizing multiple CPU cores beyond the GIL)
            ├── Uvicorn Worker 1 (single-process uvloop event loop for high-concurrency async I/O)
            ├── Uvicorn Worker 2
            └── ...
  ```
  *(Or run `uvicorn app:app --workers N` directly.)*

---

## 6. Cross-Language Differences Quick Reference

Compact contrasts against **Java / C / C++ / Go / JS / Rust** (scoping, OOP, and copy internals are covered in Section 3).

### 6.1 Division (`/` vs. `//`), Modulo (`%`), and `round()`

- **Division**: **`/`** always returns **`float`** (`4 / 2 == 2.0`, no need for `3.0 / 2`); **`//`** uses **floor division (toward $-\infty$)**, `-3 // 2 == -2` (whereas C / C++ / Java / Go / Rust integer `/` truncates toward `0` to `-1`; use `int(a / b)` in Python, noting float precision above `2^53`).
- **Modulo `%`**: Every language satisfies **`a % b = a - integer_quotient * b`** — C / C++ / Java / Go / JS / Rust match the sign of **dividend `a`**; Python matches the sign of **divisor `b`** (`[0, b - 1]` if `b > 0`; `[b + 1, 0]` if `b < 0`):

| Expression | C / C++ / Java / Go / JS / Rust | Python |
| :--- | :---: | :---: |
| `7 % 3` | `1` | `1` |
| `-7 % 3` | **`-1`** | **`2`** |
| `7 % -3` | **`1`** | **`-2`** |
| `-7 % -3` | `-1` | `-1` |

> In Java, both **`((a % MOD) + MOD) % MOD`** and **`Math.floorMod(a, MOD)`** match Python's `a % MOD` for **both `MOD > 0` and `MOD < 0`**, whereas `if (r < 0) r += MOD` only works for `MOD > 0`.

- **`round()` banker's rounding**: Rounds half to the nearest even integer (`round(2.5) == 2`, `round(3.5) == 4`, unlike Java/C++); use `decimal.Decimal.quantize` for strict half-up rounding.

---

### 6.2 Numerics, Comparisons, Booleans, and Operators

| Difference | Python Behavior | vs. Other Languages | Best Practice |
| :--- | :--- | :--- | :--- |
| **No `++` / `--`** | `i++` is a syntax error; `++i` parses as `+(+i)` and **does not increment** | C / C++ / Java / Go / JS support increment | Use `i += 1` |
| **Arbitrary-Precision `int` & `~x`** | No overflow; `~x == -(x + 1)` uses infinite two's complement | Fixed 32/64-bit integers in C/C++/Java/Go/Rust | Mask with `& 0xFFFFFFFF` for 32-bit bit-twiddling |
| **`==` vs. `is`** | **`==` compares value; `is` compares identity `id()`** (small-int cache `[-5, 256]`) | Opposite of Java (`==` identity, `.equals` value) | Use `==` for values; `is` only for `is None` / `is not None` |
| **`bool` Subclasses `int`** | `True == 1`, `False == 0`; `{1: 'a', True: 'b'}` collapses to 1 key | Distinct types in Java / Go / Rust | Avoid mixing `bool` and `0`/`1` as keys |
| **Empty Containers Are Falsy** | `[]`, `{}`, `set()`, `""`, `0`, `None` are Falsy; yet `[] == False` is `False` | `[]` and `{}` are Truthy in JS | Write `if not arr:`; distinguish `0` from `None` with `if x is None:` |
| **`and` / `or` Return Operands** | Short-circuits and returns the deciding operand (`0 or 5 == 5`), like JS | Java / C++ / Go / Rust return `bool` | Wrap in `bool(...)` if a strict boolean is needed |
| **Bitwise Precedence** | `&`, `\|`, `^` bind **tighter** than `==`, `!=` | `==` binds tighter than `&` in C / C++ / Java | Always parenthesize: `(x & 1) == 0` |
| **Type Hints Not Enforced** | Annotations do not fail at runtime on mismatched types | Compile-time enforced in Java / Go / Rust | Use `mypy`/`pyright` statically and `Pydantic` at runtime |
| **`NaN` Equality** | `float('nan') == float('nan')` is `False` | Standard IEEE 754 | Use `math.isnan(x)` |

---

### 6.3 Container, Exception, and Runtime Pitfalls

| Pitfall | Python Behavior | vs. Other Languages | Fix |
| :--- | :--- | :--- | :--- |
| **Missing Dict Key** | `d[k]` raises `KeyError` | Java `null`; Go zero value; JS `undefined`; C++ `mp[k]` auto-inserts `0` | Use `d.get(k, 0)`, `defaultdict`, or `Counter` |
| **`heapq` Tuple Tie-Breaking** | `(val, obj)` compares `obj` when `val` ties; raises `TypeError` if `obj` lacks `<` | Custom comparators can inspect specific fields | Insert a monotonic tie-breaker `(val, idx, obj)` |
| **Low Default Recursion Limit** | Default limit is **1000** frames (`RecursionError`) | Much deeper default stacks in C / C++ / Java / Rust | `sys.setrecursionlimit(10**6)` or convert to iteration |
| **Mutating While Iterating** | Adding/deleting `dict`/`set` keys raises `RuntimeError`; deleting from `list` skips items | Java throws `ConcurrentModificationException` | Iterate over a copy `list(d)` or build a new comprehension |
| **Exception Syntax** | `except A, B:` is invalid; bare `except:` catches `KeyboardInterrupt` / `SystemExit` | — | Parenthesize `except (A, B):`; catch `except Exception:` |
| **Immutable Strings** | `s[0] = 'a'` raises `TypeError` | C++ `std::string` is mutable | Convert to `list(s)`, edit, then `"".join(...)` |
| **No Implicit String Coercion** | `"a" + 1` raises `TypeError` | Java / JS coerce `1` to `"1"` | Use `f"a{1}"` or `"a" + str(1)` |
| **1-Element Tuple & One-Shot Iterators** | `(1)` is an `int`; iterators (`reversed`, `zip`, `merge`) exhaust after one pass | Similar to Java `Stream` | Write `(1,)`; materialize with `list(it)` if reused |
