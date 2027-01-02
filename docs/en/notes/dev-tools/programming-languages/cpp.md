---
date:
  created: 2026-12-06
  updated: 2026-12-15
tags:
  - C++
---

# C++

For coding assessments and ACM-mode algorithmic problem solving only.

---

## Template

```cpp
#include <bits/stdc++.h>
using namespace std;

constexpr int MOD = 1e9 + 7;
using ll = long long;

void solve() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    // Core logic goes here

    cout << n << '\n'; // Always use '\n' instead of endl to avoid frequent buffer flushes
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        solve();
    }
    return 0;
}
```

**`using` / `constexpr` vs `typedef` / `const`**:

- **Identical performance**: In typical coding assessment scenarios, both styles compile to the same machine code and run at the same speed.
- **`using` vs `typedef`**: `using` follows `NewName = OriginalType`, which reads more clearly and natively supports template aliases that `typedef` cannot express.
- **`constexpr` vs `const`**: `const` defaults to runtime read-only and is only a compile-time constant when initialized as an integral or enum type with a compile-time constant expression (in C++, `char` and `bool` also count as integral types); `constexpr` enforces compile-time constant semantics and also supports non-integral types like `double` as well as compile-time functions.
- **Practical advice**: For C++11 and above, prefer `using` and `constexpr` consistently. For `constexpr/const int N = 1e9`, note that `1e9 + 7` is a `double` literal and goes through type conversion—watch precision (`double` has 53 bits of binary significand, roughly 15–16 decimal digits), or simply write `1000000007`.

**`constexpr`**:

```cpp
// constexpr compile-time constant
constexpr int MOD = 1e9 + 7;
```

**`using`**:

```cpp
// using keyword

// Plain aliases (fixed types)
using ll = long long;
using PII = pair<int, int>;

// Template aliases (parameterized types)
template<typename T>
using P = pair<T, T>;
P<int> a;
P<long long> b;
P<string> c;

template<typename T>
using min_heap = priority_queue<T, vector<T>, greater<T>>;
min_heap<int> pq1;
min_heap<pair<int, int>> pq2; // Ready to use for Dijkstra, etc.

template<typename T>
using Grid = vector<vector<T>>;
Grid<int> dp(n, vector<int>(m, 0));
```

---

## Common Operations

You don't actually have to memorize most of these—you can implement them yourself, and STL can be combined with structs. If you'd rather not memorize much, just remember `swap`.

### Common Functions

#### `fill()` / `memset()`

| Comparison | `std::fill` (`<algorithm>`) | `memset` (`<cstring>`) |
| :--- | :--- | :--- |
| **Assignment unit** | By **element** | By **byte** |
| **Allowed values** | **Any value** (e.g., `1`, `1e9`, floating-point values) | Generally only safe for `0`, `-1`, `0x3f` |
| **Applicable targets** | Raw arrays, sequence containers like `vector`/`deque`/`string` | Raw arrays (**never** use directly on STL container objects themselves) |
| **Complexity** | Time `O(N)`, Space `O(1)` | Time `O(N)`, Space `O(1)` |

**Common usage**:

```cpp
// fill: half-open range [first, last)
fill(v.begin(), v.end(), 1e9); // STL containers like vector
vector<vector<int>> dp(n, vector<int>(m)); // 2D vector (rows are not contiguous, must fill row by row)
for (auto& row : dp) {
    fill(row.begin(), row.end(), 1e9);
}
fill(a, a + n, -1);              // Raw 1D array
fill(&g[0][0], &g[0][0] + n * m, 0); // Raw 2D array

// memset: zero out or initialize to infinity byte-by-byte
memset(a, 0, sizeof(a));         // Set all to 0
memset(a, -1, sizeof(a));        // Set all to -1
memset(a, 0x3f, sizeof(a));      // ~1.06e9 for int (commonly used as INF)
```

**Recommendation**: Prefer `fill` for problem solving—it is safe and type-agnostic (under `-O2`, filling with `0`/`-1` is usually optimized to match `memset` speed); `memset` is handier for zeroing raw arrays or filling them with `0x3f`.

#### `swap(a, b)`

Swaps the values of two variables of the **same type**. In algorithm problems, the real value of `swap` isn't swapping two `int`s, but **`O(1)` swapping of STL containers**.

| Type | Complexity | Underlying Mechanism |
| :--- | :--- | :--- |
| **Primitive / value types** (`int`, `double`, `pair`, `nums[i], nums[j]`, etc.) | `O(1)` | Swaps values directly (uses move semantics since C++11; typically register-only after optimization) |
| **Dynamic STL containers** (`vector`, `string`, `set`, `map`, `deque`, etc.) | **`O(1)`** | **Only swaps internal pointers and metadata such as size** (most **dynamic STL containers** like `vector`, `set`, `map`, `list` do not store elements inline inside the object itself—only a few **internal pointers** to heap memory plus small metadata like `size`; `std::array` is an exception), without copying elements |
| **Fixed-size arrays** (`std::array`, C-style array `int a[N]`) | **`O(N)`** | Elements live directly inside the object with no heap pointers to swap, so elements must be swapped one by one |

```cpp
// Primitive types
int x, y;
int nums[10000];
swap(x, y); // O(1)
swap(nums[i], nums[j]); // O(1)

// Fixed-size arrays
int a[100000], b[100000];
swap(a, b);            // O(N): swaps 100000 elements one by one

// Dynamic STL containers
vector<int> v1(100000), v2(100000);
swap(v1, v2);          // O(1): only swaps internal pointers
v1 = v2; // Regular copy assignment: Time O(n), Space O(1)
```

You can also **completely release container memory (to prevent MLE, occasionally useful)**:

`v.clear()` only removes elements without releasing allocated capacity; under tight memory limits, swap with an empty temporary object:

```cpp
vector<int>().swap(v); // Immediately frees heap memory held by v in O(1)
```

However, for nested containers (such as `vector<string>` or `vector<vector<int>>`), it is `O(N)`: when the temporary object is destroyed, it must iterate through all `N` elements and invoke each `string` or inner `vector` destructor to free their individual heap allocations, making the total complexity `O(N)`.

#### `max(a, b)` / `min(a, b)`

Returns the maximum/minimum of two (or more) values of the **same type**.

```cpp
int a = 3, b = 5, c = 2;
int m1 = max(a, b);           // Two values: 5
int m2 = min({a, b, c});      // Multiple values (C++11+, brace-enclosed): 2
int m3 = max({1, 4, 2, 8});   // 8
```

Handling mismatched types:

1. **Explicitly specify the template type**:

    ```cpp
    max<long long>(a, b);
    max<int>(a, v.size());
    ```

2. **Cast one side**:

    ```cpp
    max((long long)a, b);
    max(a, (int)v.size());
    ```

**Custom comparator**: Pass a third argument (just like `sort`, supporting lambdas or functors), e.g., comparing by absolute value: `max(a, b, [](int x, int y) { return abs(x) < abs(y); })`. Memorizing functors alone is enough—it works everywhere and reduces mental load.

**Tie-breaking**: When `a == b`, both `min(a, b)` and `max(a, b)` are specified by the standard to return the **first argument `a`**.

#### `max_element(first, last)` / `min_element(first, last)`

Linearly scans the half-open range `[first, last)` and returns an **iterator (or pointer)** to the **first** maximum or minimum element.

```cpp
// vector
vector<int> v = {3, 1, 4, 1, 5};
int v_mx = *max_element(v.begin(), v.end());
int v_idx = min_element(v.begin(), v.end()) - v.begin();
int sub_mx = *max_element(v.begin() + l, v.begin() + r + 1); // Same pattern below

// string (compared by ASCII code)
string s = "cadb";
char s_mx = *max_element(s.begin(), s.end());
int s_idx = min_element(s.begin(), s.end()) - s.begin();

// Raw array
int mx = *max_element(a, a + n);
int mn = *min_element(a, a + n);
int sub_mx = *max_element(a + l, a + r + 1);
```

**Always check for empty**: On an empty container it returns `end()`; directly dereferencing `*max_element(...)` causes out-of-bounds crash (RE). Never dereference when empty.

**Tied extrema**: If multiple elements share the maximum/minimum value, the earliest one is returned.

#### `pow(x, n)`

`pow` performs floating-point arithmetic, which is slower than integer math and can lose precision (`long long` values above `2^53` produce wrong results, and in some environments even casting small integers to `int` can truncate `24.999999` into `24`).

- **Squares / cubes**: Write `x * x`, `x * x * x` directly.
- **Powers of two (`2^n`)**: Use bit shifts `1 << n` (`int`) or `1LL << n` (`long long`).
- **Large exponents (or modular exponentiation)**: Write **binary exponentiation** by hand.

```cpp
long long qpow(long long a, long long b) {
    long long res = 1;
    while (b > 0) {
        if (b & 1) res *= a;
        a *= a;
        b >>= 1;
    }
    return res;
}
```

#### `sqrt(x)`

Taking square roots of `long long`: `sqrt(x)` loses precision.

When `x` is a `long long` on the order of `10^18`, converting it to `double` drops precision, so `sqrt(x)` can be off by ±1.

**Safe approach**: Use the `long double` overload `sqrtl(x)`, or adjust afterward with two short loops (safest):

```cpp
long long r = sqrtl(x);
while ((r + 1) * (r + 1) <= x) r++;
while (r * r > x) r--;
```

*(If `x` is close to `LLONG_MAX`, `(r + 1) * (r + 1)` may overflow; rewrite it as `r + 1 <= x / (r + 1)`.)*

Common use of `sqrt(x)`: trial division for primality testing / enumerating divisors.

Avoid writing `i <= sqrt(n)` in loop conditions (it involves floating-point conversion and may recompute under unoptimized builds); use integer arithmetic instead:

```cpp
// Recommended: pure integer math, no precision issues
for (long long i = 2; i <= n / i; i++) {
    // ...
}
```

### Custom Sorting

**One template for every scenario**: a functor (`struct Cmp`).

```cpp
struct Node {
    int x, y;
};

// 1. Define a reusable comparator (functor)
struct Cmp {
    bool operator()(const Node& a, const Node& b) const {
        if (a.x != b.x) return a.x < b.x;
        return a.y > b.y;
    }
};

// 2. Works across all containers/algorithms:

// Custom structs
sort(v.begin(), v.end(), Cmp());               // Pass an object: with parentheses Cmp()
set<Node, Cmp> s;                              // Pass a type: without parentheses Cmp
map<Node, int, Cmp> mp;                        // Pass a type: without parentheses Cmp
priority_queue<Node, vector<Node>, Cmp> pq;    // Pass a type: without parentheses Cmp

// Built-in types
sort(a.begin(), a.end(), Cmp());
set<int, Cmp> s;
priority_queue<int, vector<int>, Cmp> pq;
```

### Common STL Containers

#### `vector`

Dynamic array. Usually grows by 2x when reallocating (GCC/Clang typically **2x**, Windows MSVC typically **1.5x**), keeping some spare reserved capacity.

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Random access | `v[i]` / `v.front()` / `v.back()` | `O(1)` | Contiguous memory, cache-friendly |
| Push back | `v.push_back(x)` / `v.emplace_back(x)` | Amortized `O(1)` | Single `O(N)` when reallocation triggers |
| Pop back | `v.pop_back()` | `O(1)` | Does not free allocated capacity |
| Middle insert/erase | `v.insert(it, x)` / `v.erase(it)` | `O(N)` | Shifts trailing elements |
| Size / empty check | `v.size()` / `v.empty()` | `O(1)` | `size()` returns an unsigned integer |
| Clear / resize | `v.clear()` / `v.resize(n, val)` | `O(N)` | `clear()` keeps capacity (`size=0`, allocated memory retained: `capacity!=0` for performance) / `v.resize(n, val)`: `size=n, capacity=n`. Elements can be indexed via `v[i]`; `v.push_back(x)` appends after position `n` |
| Reserve capacity | `v.reserve(n)` | `O(N)` | Avoids repeated reallocation copies; `v.reserve(n)` gives `size=0, capacity=n`. Must insert via `push_back` / `emplace_back`—writing `v[i] = x` directly goes out of bounds. |

#### `string`

Character string; **mutable** object.

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Random access | `s[i]` / `s.front()` / `s.back()` | `O(1)` | |
| Append char | `s.push_back(c)` / `s += c` | Amortized `O(1)` | `s.pop_back()` is `O(1)` |
| Append string | `s += t` | Amortized `O(|t|)` | **Pitfall**: `s = s + t` is `O(|s| + |t|)` |
| Substring | `s.substr(pos, len)` | `O(len)` | Returns a new string; omits `len` to slice to the end |
| Find substring | `s.find(t, pos)` | Worst `O(|s| · |t|)` | Returns `string::npos` if not found |
| Insert / erase | `s.insert(pos, t)` / `s.erase(pos, len)` | `O(N)` | Shifts trailing characters |
| Length / empty check | `s.size()` / `s.length()` / `s.empty()` | `O(1)` | |

#### `set`

Each node stores extra pointers (left child, right child, parent) plus node color, so its constant memory overhead is larger than `vector`.

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Insert | `s.insert(x)` | `O(log N)` | Ignored if already present |
| Erase by value | `s.erase(x)` | `O(log N)` | In `multiset`, removes all elements equal to `x` |
| Erase by iterator | `s.erase(it)` | Amortized `O(1)` | Use this in `multiset` to remove a single occurrence |
| Find / count | `s.find(x)` / `s.count(x)` | `O(log N)` | `find` returns `s.end()` if absent |
| Binary search | `s.lower_bound(x)` / `s.upper_bound(x)` | `O(log N)` | First iterator `>= x` / `> x` respectively |
| Min / max | `*s.begin()` / `*s.rbegin()` | `O(1)` | Container must be non-empty |
| Size / empty / clear | `s.size()` / `s.empty()` / `s.clear()` | `O(1)` / `O(1)` / `O(N)` | |

#### `map`

Same as `set`, with higher per-node tree overhead.

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Access / modify | `m[k]` | `O(log N)` | **Note**: inserts a default value if `k` does not exist |
| Insert | `m.insert({k, v})` / `m.emplace(k, v)` | `O(log N)` | Does not overwrite if `k` already exists |
| Erase by key | `m.erase(k)` | `O(log N)` | Erasing by iterator `m.erase(it)` is amortized `O(1)` |
| Lookup / membership | `m.find(k)` / `m.count(k)` | `O(log N)` | Use `find`/`count` for read-only lookups to avoid accidental insertions from `m[k]` |
| Binary search | `m.lower_bound(k)` / `m.upper_bound(k)` | `O(log N)` | Binary search by `key` |
| Size / empty / clear | `m.size()` / `m.empty()` / `m.clear()` | `O(1)` / `O(1)` / `O(N)` | |

**`set` / `map` Core Comparison**

**With vs. without `unordered_`**: without the prefix, backed by a **red-black tree** (automatically ordered); with `unordered_`, backed by a **hash table** (unordered).

| Container | Backing Structure | Ordered | Duplicate Keys | Insert/Erase/Find Complexity | Typical Characteristics |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`set`** | Red-black tree | Ordered | No | `O(log N)` | Deduplicated + sorted; supports `lower_bound` |
| **`multiset`** | Red-black tree | Ordered | **Yes** | `O(log N)` | Allows duplicates; useful for dynamic sorted sequences / sliding windows |
| **`unordered_set`** | Hash table | Unordered | No | Avg `O(1)`, worst `O(N)` | Fast deduplication/lookup only; no `lower_bound` |
| **`map`** | Red-black tree | Ordered by key | No | `O(log N)` | Supports `m[k]`; automatically sorted by key |
| **`multimap`** | Red-black tree | Ordered by key | **Yes** | `O(log N)` | **No `m[k]`** (one key maps to multiple values) |
| **`unordered_map`** | Hash table | Unordered | No | Avg `O(1)`, worst `O(N)` | Supports `m[k]`; common for frequency counting / hash mapping |

*(Note: the standard library also has `unordered_multiset` and `unordered_multimap`, though they are rarely used in problem solving.)*

In practice, `multimap` is rarely used directly—`map<K, vector<V>>` or `unordered_map<K, vector<V>>` is usually more ergonomic.

**Limitations and risks of `unordered_` containers**:

- **No default hash for `pair` / `array` keys**: The standard library does not provide a default hash for `pair<int, int>` or `vector<int>`, so `unordered_set<pair<int, int>>` fails to compile (whereas `set<pair<int, int>>` works out of the box since it only requires `<`).
- **TLE risk in competitive programming (anti-hash tests)**: `unordered_map` / `unordered_set` are `O(1)` on average, but degrade to `O(N)` under heavy hash collisions.
    - On LeetCode, they are usually fine and faster than `map` / `set`.
    - In ACM contests such as Codeforces, problem setters often craft anti-hash test cases targeting GCC's default hash, causing `unordered_map` to TLE; the safe option is switching to `map` or writing a custom hash function.

#### `priority_queue`

Backed by `vector` by default.

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Push | `pq.push(x)` / `pq.emplace(x)` | `O(log N)` | Max-heap by default |
| Pop | `pq.pop()` | `O(log N)` | Removes top element; returns nothing |
| Peek top | `pq.top()` | `O(1)` | Must be non-empty |
| Size / empty check | `pq.size()` / `pq.empty()` | `O(1)` | **No `clear()`**; reassign or pop in a loop to clear |
| Build from range | `priority_queue<int> pq(v.begin(), v.end())` | `O(N)` | Faster than repeated `push` (`O(N log N)`) |

#### `queue` / `deque`

`queue` is backed by `deque` by default; `deque` uses segmented contiguous memory blocks with a slightly higher constant factor than `vector`.

**`queue`** (FIFO; no random access or iteration):

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Enqueue at back | `q.push(x)` / `q.emplace(x)` | `O(1)` | |
| Dequeue from front | `q.pop()` | `O(1)` | Returns nothing |
| Access front / back | `q.front()` / `q.back()` | `O(1)` | Must be non-empty |
| Size / empty check | `q.size()` / `q.empty()` | `O(1)` | No `clear()` |

**`deque`** (double-ended queue; supports random access and iteration):

| Operation | Syntax | Time Complexity | Notes |
| :--- | :--- | :--- | :--- |
| Push front / back | `dq.push_front(x)` / `dq.push_back(x)` | `O(1)` | Commonly used for monotonic queues and 0-1 BFS |
| Pop front / back | `dq.pop_front()` / `dq.pop_back()` | `O(1)` | |
| Random access | `dq[i]` / `dq.front()` / `dq.back()` | `O(1)` | Slightly higher constant factor than `vector` |
| Middle insert / erase | `dq.insert(it, x)` / `dq.erase(it)` | `O(N)` | |
| Size / empty / clear | `dq.size()` / `dq.empty()` / `dq.clear()` | `O(1)` / `O(1)` / `O(N)` | |

#### Iterators

| Container Category | Common Containers | Iterator Category | `begin()` / `end()` | Supported Movement | Common Problem-Solving Limits |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Random-access sequences** | `vector`, `deque`, `array`, `string` | Random access | Yes | `++`, `--`, `it + k`, `it1 - it2` | Full capabilities; supports `std::sort` and `rbegin()` |
| **Doubly linked / ordered associative** | `list`, `set`, `multiset`, `map`, `multimap` | Bidirectional | Yes | `++`, `--` (supports `rbegin()`) | **No `it + 1`** (use `++it` or `next(it)`); no `std::sort` |
| **Singly linked / unordered associative** | `forward_list`, `unordered_set`, `unordered_map` (incl. `multi`) | Forward | Yes | `++` only | **No `--`**; no `rbegin()` / `rend()` |
| **Container adapters / bitset** | `stack`, `queue`, `priority_queue`, `bitset` | **None** | **None** | Dedicated APIs only (`top()` / `front()` / `[]`) | Cannot use range-based `for` or pass directly to STL algorithms |

To read the last element, use `c.back()` (sequence containers) or `*prev(c.end())` / `*c.rbegin()` (bidirectional or stronger containers when `back()` is unavailable). In particular, **`c.rbegin()`** (reverse begin) returns a **reverse iterator** pointing to the **last valid element** (incrementing it with `++` moves backward).

---

## Optimization

This section does not cover algorithmic/logic optimizations (such as DFS pruning), only C++ language- and compiler-level optimizations.

### C++ Time Limit Estimation

- Time complexity: Without `-O2`, C++ handles roughly `10^7~10^8` operations per second; with `-O2`, roughly `10^8~10^9` operations per second.
- Space complexity: Rarely exceeds limits.

### Passing Arrays to Functions

A function parameter written as `int nums[]` automatically decays to a pointer `int* nums`. On each recursive call, **only the base address of the array is passed** (8 bytes on 64-bit systems), rather than copying the entire array.

```cpp
void quick_sort(int nums[], int l, int r)
```

Note: Each individual call has constant `O(1)` overhead, while the total number of calls is linear `O(N)`. The cost of passing a pointer **once** is independent of input size, but the **total number of recursive calls** scales with `N` (`10^5`: ~0.5–2 ms; `10^7`: ~50–150 ms, roughly 3%–8% slower).

With `-O2` enabled, the compiler can usually recognize that `nums` always points to the same global array throughout recursion and either eliminate the parameter or pin it in a register, making the difference virtually zero regardless of `N`.

### `-O2` Optimization

With `-O2`, the compiler deeply restructures the generated machine code for a **major speedup** (typically 2–10x faster, and even larger gains with STL). Without optimization (default `-O0`), the compiler translates your code line by line—great for debugging, but slow at runtime.

| Dimension | Unoptimized (`-O0`) | With `-O2` |
| :--- | :--- | :--- |
| **Runtime speed** | Slow; many redundant instructions and memory accesses | Fast; close to hand-written assembly |
| **STL container performance** | Noticeably slower than raw arrays (abstraction overhead) | Most abstraction overhead eliminated; close to raw arrays |
| **Debugging experience** | Good; stepping maps 1-to-1 to source lines | Poor; variables may be optimized out and line numbers jump |
| **Undefined behavior (UB)** | Sometimes "luckily" appears to work | Much more likely to trigger WA, RE, or infinite loops |
| **Compile speed** | Fastest | Slightly slower (barely noticeable on single-file contest code) |

### What Does `-O2` Actually Do?

- **Function inlining**: Expands small functions like `swap`, `max`, and STL member functions directly at the call site, removing stack-frame and jump overhead.
- **Register allocation**: Keeps loop indices (`i`, `j`) and hot pointers (like `q` above) directly in CPU registers, drastically cutting memory accesses.
- **Loop optimization & dead-code elimination**: Hoists loop-invariant expressions out of loops and strips unreachable or unused code.
- **Zero-cost STL abstraction**: Under `-O0`, `vector` indexing or iterator traversal goes through multiple wrapper calls; under `-O2`, the compiler strips those layers away to emit machine code nearly identical to raw arrays.

### Most Common Pitfalls Under `-O2`

In competitive programming and problem solving, the biggest hazard under `-O2` is **Undefined Behavior (UB)**. Under `-O2`, the compiler strictly assumes your program never triggers UB; if it does, code that passed under `-O0` can break abruptly:

1. **Missing `return` in a non-`void` function**: Under `-O0` it might accidentally return whatever lingered in a register; under `-O2` it often causes RE or garbage output.
2. **Signed integer overflow**: For instance, if `int` overflows to a negative number, the compiler may assume `a + 1 > a` is always true and optimize away your termination check, causing an infinite loop.
3. **Out-of-bounds array access or uninitialized local variables**: Altered stack layouts and optimization assumptions easily produce unpredictable bugs.

Use default `-O0` for local debugging, and test with `-O2` (and ideally `-Wall` for warnings) before submitting to major OJs (like AcWing, Luogu, Codeforces—most enable `-O2` by default) or official contests.

#### Why Does UB Blow Up Under `-O2`?

There is one core reason: **the C/C++ standard allows the compiler to treat "the program will never trigger UB (Undefined Behavior)" as a mathematical axiom.**

Under `-O0`, the compiler dutifully translates C++ line by line into assembly. Under `-O2`, it performs aggressive algebraic simplifications assuming UB is impossible—so if your code actually triggers UB, the generated machine code can diverge completely from your intent:

1. **Missing `return` in a non-`void` function**

    The compiler assumes execution can never reach the end of a non-`void` function without returning, so it marks the end as **unreachable** and may even omit the final `ret` instruction. At runtime, the CPU falls straight through into whatever function sits next in memory, usually causing RE (segfault) or bizarre output.

2. **Signed integer overflow**

    C++ defines unsigned integer (`unsigned`) overflow as well-defined wrap-around (modulo arithmetic), whereas **signed integer (`int`, `long long`) overflow is UB**. The compiler can therefore legally deduce that `a + 1 > a` always holds. If a loop relies on overflow to stop (e.g., `for (int i = 1; i > 0; i++)`), `-O2` may fold `i > 0` into `true`, turning it into an infinite loop.

3. **Out-of-bounds access or uninitialized local variables**

    - **Out-of-bounds access**: The compiler assumes any access `a[i]` implies `i` is in bounds and may optimize away your subsequent bounds check:
        - **Check first, access second (safe)**:

            ```cpp
            if (i > 0) a[i] = a[i - 1] + 1;
            ```

            When `i <= 0`, `a[i - 1]` is never evaluated, so no UB occurs and the compiler will never remove this `if`.

        - **Access first, check second (can be optimized away)**:

            ```cpp
            int a[10];
            int x = a[i];      // 1. Accesses a[i] first, so the compiler deduces i must be in [0, 9]
            if (i >= 10) {     // 2. Based on that deduction, i >= 10 is assumed always false and deleted!
                return -1;
            }
            ```

            Likewise, `if (a[i] == 0 && i < 10)` is dangerous (it accesses `a[i]` first), whereas `if (i < 10 && a[i] == 0)` is completely safe (short-circuiting `&&` prevents evaluating `a[i]` when `i < 10` is false).

        In one sentence: **always place bounds checks before array access (or on the left side of `&&`), and `-O2` will never remove your check.**

    - `-O2` also rearranges stack variable layout: an out-of-bounds write that harmlessly hit padding bytes under `-O0` may overwrite a loop variable or return address under `-O2`.
    - **Uninitialized local variables**: Under `-O0`, reading one picks up whatever leftover value is on the stack (sometimes 0 by luck); under `-O2`, the variable may stay in a register, or the compiler may treat its value as indeterminate and eliminate branches depending on it.

### Differences Between `-O0`, `-O1`, `-O2`, `-O3` (and Are There `-O4`, `-O5`, or Others?)

Using the most common GCC and Clang compilers as examples:

| Level | Core Characteristic | Typical Optimizations | Best Use Case |
| :--- | :--- | :--- | :--- |
| **`-O0`** | **No optimization** (default) | Line-by-line translation; variables kept in memory; redundant code left intact. | Local step-by-step debugging with exact source mapping. |
| **`-O1`** | **Basic optimization** | Dead-code elimination, basic register allocation, simple expression folding—without noticeably increasing compile time or binary size. | Wanting moderate speedup while keeping compilation fast. |
| **`-O2`** | **Standard full optimization** | Enables almost all optimizations that **do not significantly bloat binary size**: inlining, loop optimization, instruction scheduling, eliminating STL abstraction overhead, etc. | **Default choice for most OJs and production builds**; best overall tradeoff. |
| **`-O3`** | **Aggressive optimization** | Builds on `-O2` with more aggressive inlining, **loop unrolling**, auto-vectorization (SIMD), trading larger binary size for speed. | Compute-heavy workloads (matrix math, image processing). |

> **Note**: `-O3` is not always faster than `-O2`. Aggressive loop unrolling and inlining enlarge machine code; if it overflows the CPU's instruction cache (I-Cache), performance can actually drop.

- **About `-O4`, `-O5`, and higher numbers**: In modern GCC and Clang, **`-O4` and above are equivalent to `-O3`** and enable no extra optimizations. (In older Clang versions, `-O4` enabled link-time optimization LTO, which has since been replaced by the standalone `-flto` flag.)
    - GCC and Clang accept any non-negative integer within integer range (e.g., `-O9`, `-O100`, even `-O999`); any number above 3 is treated as `-O3`. Negative numbers or integers out of range cause a compiler error.
- **Other real special optimization flags**:
    - **`-Ofast`**: Builds on `-O3` while **relaxing strict standard compliance** (chiefly enabling `-ffast-math`, allowing floating-point reordering and ignoring `NaN`/infinities). Speeds up floating-point math, but can introduce precision drift or logic bugs.
    - **`-Os`**: Optimizes for **smaller binary size** (based on `-O2`, disabling optimizations that increase size); common in embedded development.
    - **`-Oz`**: Compresses binary size even more aggressively than `-Os` (supported by Clang and newer GCC).
    - **`-Og`**: **Optimization tailored for debugging**—faster than `-O0` while preserving variable inspection and line mapping as much as possible.

### `scanf`/`printf`, `cin`/`cout`, and `cin`/`cout` Optimization

By default, `cin`/`cout` is slower than `scanf`/`printf` because of two legacy mechanisms:

1. **Synchronization with C standard streams (biggest bottleneck)**: C++ enables `sync_with_stdio(true)` by default so mixing `cin`/`scanf` or `cout`/`printf` in the same program keeps I/O ordering consistent. To maintain synchronization, C++ streams cannot fully rely on their own independent buffers and must coordinate with C streams on every operation, incurring heavy overhead.
2. **Tying `cin` to `cout`**: By default, `cin` is tied to `cout` (`cin.tie(&cout)`). Before every `cin` read, `cout`'s buffer is forcibly flushed. This is useful for interactive CLI prompts (ensuring the prompt appears before waiting for input), but causes excessive redundant flushes in algorithm problems.

Speed comparison across toggle combinations (using `scanf`/`printf` as baseline):

Actual timings depend on compiler, standard library implementation, and input volume. On mainstream Linux + GCC judges, typical behavior is as follows (assuming `'\n'` is used instead of `endl`):

| Configuration | Speed Relative to `scanf`/`printf` | Why |
| :--- | :--- | :--- |
| **Default `cin`/`cout`** | **Significantly slower** (often 2–4x slower) | Pays both stream-sync overhead and tied-flush overhead. |
| **Both enabled**: `sync_with_stdio(false);` `cin.tie(nullptr);` | **On par, or even faster** | With both bottlenecks removed, `cin`/`cout` resolves types at **compile time** via function overloading, avoiding `scanf`/`printf`'s **runtime** parsing of format strings like `"%d"`. |
| **Only `sync_with_stdio(false)`** | **Depends on I/O pattern** | If the problem reads all input first and prints all output at the end, speed is close to enabling both (`cout` buffer is empty during reads, so flushes cost almost nothing); for **multiple test cases interleaving reads and writes**, every `cin` flushes `cout` and slows down noticeably. |
| **Only `cin.tie(nullptr)`** | **Still very slow** | The biggest bottleneck (C stream sync) remains enabled, so untying alone yields very limited speedup. |

**Two caveats after enabling fast I/O**:

- **Do not use `endl`**: `endl` outputs `'\n'` **and forces a flush of the `cout` buffer**. Using `endl` inside a loop largely negates fast I/O—just use `'\n'`.
- **Do not mix C and C++ I/O**: Once `sync_with_stdio(false)` is set, `cin`/`cout` and `scanf`/`printf` maintain separate buffers; mixing them easily scrambles input/output order.
