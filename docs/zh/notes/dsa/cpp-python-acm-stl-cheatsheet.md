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

# C++ 与 Python 算法笔试速查：ACM 模板与常用标准库（STL）

整理一份面向算法笔试、技术面试与程序设计竞赛的 C++ / Python 速查手册，包含两部分：高效通用的 ACM 模式输入输出模板，以及 C++ STL 与 Python 标准库高频容器、算法与避坑清单。

## 一、ACM 模式通用输入输出模板

在线笔试（如牛客、赛码、CCF CSP 等）大多采用 ACM 模式，需要自己处理标准输入输出。下面各给出一份拿来即用的通用模板。

### 1.1 C++ 通用模板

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

    // 编写核心逻辑

    cout << n << '\n'; // 输出一律用 '\n'，避免 endl 频繁刷新缓冲区
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T = 1;
    // cin >> T; // 多组测试数据时取消本行注释
    while (T--) {
        solve();
    }
    return 0;
}
```

!!! tip "C++ 输入输出与现代写法小贴士"
    - **读到文件末尾（EOF）**：把 `main` 中循环改为 `while (cin >> n) { ... }` 即可。
    - **读取含空格的整行**：混合使用 `cin >> n` 和 `getline` 时，写成 `getline(cin >> ws, line)`，可自动吃掉上一行残留的换行符。
    - **`using` / `constexpr` vs `typedef` / `const`**：笔试中与 `typedef long long LL;`、`const int MOD = 1e9 + 7;` 性能完全等价，按个人习惯任选即可。

### 1.2 Python 通用模板

```python
import sys

sys.setrecursionlimit(300000)  # 调高递归深度，防止 DFS / 树遍历爆栈（默认仅 1000）
input = sys.stdin.readline     # 替换内置 input，显著提速

def solve():
    out = []

    T = 1
    # T = int(input())  # 多组测试数据时取消本行注释
    for _ in range(T):
        n = int(input())
        arr = list(map(int, input().split()))
        # s = input().strip()  # 读字符串，去掉末尾换行符

        # 编写核心逻辑
        ans = sum(arr)
        out.append(str(ans))

    # 批量输出，避免在循环中频繁调用 print()
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    solve()
```

!!! tip "Python 防超时要点"
    - **核心逻辑放进函数里**：Python 函数内局部变量访问（`LOAD_FAST`）比全局代码明显更快。
    - **超大输入按 token 一次性读入**：如果输入规模达到 `10^5` 到 `10^6` 个整数且格式规整，可用 `it = iter(sys.stdin.read().split())`，再通过 `int(next(it))` 逐个读取。
    - **平台选择**：若笔试平台支持 **PyPy 3**，纯循环、模拟或 DP 题优先选 PyPy 3；遇到极卡常数的 1 秒时限题目时，建议直接切换 C++。

---

## 二、C++ STL 与 Python 常用标准库速查

### 2.1 核心数据结构对照一览

| 数据结构 | C++ STL | Python 常用写法 | 复杂度与说明 |
| :--- | :--- | :--- | :--- |
| 动态数组 | `vector<T>` | `list` | 尾部插删均摊 `O(1)`，随机访问 `O(1)` |
| 栈（LIFO） | `stack<T>` | `list`（`append` / `pop`） | 入栈、出栈 `O(1)` |
| 队列（FIFO） | `queue<T>` | `collections.deque`（`append` / `popleft`） | 别用 `list.pop(0)`，它是 `O(n)` |
| 双端队列 | `deque<T>` | `collections.deque` | 头尾插删均 `O(1)`，单调队列常用 |
| 优先队列 / 堆 | `priority_queue`（默认大根堆） | `heapq`（仅小根堆） | 插删 `O(log n)`；Python 大根堆存 `-x` |
| 哈希集合 | `unordered_set<T>` | `set` | 增删查均摊 `O(1)` |
| 哈希映射 | `unordered_map<K, V>` | `dict` / `defaultdict` / `Counter` | 增删查均摊 `O(1)` |
| 有序集合（红黑树） | `set<T>` / `multiset<T>` | 无内置（可用堆懒删除或有序数组模拟） | 增删查与二分 `O(log n)` |
| 有序映射（红黑树） | `map<K, V>` | 无内置 | 按 key 有序，支持 `lower_bound` |

---

### 2.2 C++ STL 完整速查

配合 `#include <bits/stdc++.h>`，以下容器与算法全部开箱即用。

#### 顺序容器：`vector` / `string` / `deque` / `list` / `array`

```cpp
// 1. vector（动态数组）
vector<int> a;
vector<int> b(n, 0);                           // 长度为 n，全初始化为 0
vector<vector<int>> g(n, vector<int>(m, 0));   // n x m 二维数组

a.push_back(x);                                // 尾插
a.emplace_back(x);                             // 原地尾插
a.pop_back();                                  // 尾删
a.front(); a.back();                           // 首/尾元素
a.size(); a.empty(); a.clear(); a.resize(n);

// 2. string（字符串）
string s = "abc";
s += "de";                                     // 尾部追加（避免写成 s = s + "de"）
s.push_back('f'); s.pop_back();
s.substr(pos, len);                            // 从 pos 截取 len 个字符
s.find("bc");                                  // 找不到返回 string::npos
to_string(123);                                // 数字转字符串
stoi("123"); stoll("123456789012");            // 字符串转 int / long long

// 3. deque（双端队列）
deque<int> dq;
dq.push_back(x);  dq.push_front(x);
dq.pop_back();    dq.pop_front();
dq.front();       dq.back();      dq[i];

// 4. list（双向链表）与 array（定长数组）
list<int> li;                                  // 配合迭代器任意位置 O(1) 插删
array<int, 3> arr = {1, 2, 3};                 // 定长数组，可直接比较大小
```

!!! warning "`vector.size()` 无符号减法陷阱"
    `a.size()` 返回无符号整数 `size_t`。当数组为空时，`a.size() - 1` 会发生下溢变成极大正数。涉及减法或循环边界时，建议写成 `(int)a.size() - 1`。

#### 容器适配器：`stack` / `queue` / `priority_queue`

```cpp
// 1. stack（栈）
stack<int> st;
st.push(x); st.pop(); st.top(); st.size(); st.empty();

// 2. queue（队列，BFS 常用）
queue<int> q;
q.push(x); q.pop(); q.front(); q.back(); q.size(); q.empty();

// 3. priority_queue（优先队列 / 堆）
priority_queue<int> max_pq;                                   // 默认大根堆
priority_queue<int, vector<int>, greater<int>> min_pq;        // 小根堆（Dijkstra / TopK 必背）

using PII = pair<int, int>;
priority_queue<PII, vector<PII>, greater<PII>> pair_min_pq;   // 按 first 再按 second 升序的小根堆

// 自定义比较器：返回 true 表示 a 优先级更低（即 a 沉底）
auto cmp = [](const PII& a, const PII& b) { return a.second > b.second; }; // second 小的在堆顶
priority_queue<PII, vector<PII>, decltype(cmp)> cpq(cmp);
```

#### 有序关联容器（红黑树，`O(log n)`）：`set` / `multiset` / `map`

```cpp
// 1. set（有序去重集合）
set<int> s;
s.insert(x);
s.erase(x);
s.count(x);                   // 0 或 1
s.find(x);                    // 找不到返回 s.end()
*s.begin();                   // 最小值
*s.rbegin();                  // 最大值
auto it1 = s.lower_bound(x);  // 第一个 >= x 的元素迭代器
auto it2 = s.upper_bound(x);  // 第一个 > x 的元素迭代器

// 2. multiset（有序可重复集合）
multiset<int> ms;
ms.erase(x);                  // 注意：会删除所有等于 x 的元素！
auto it = ms.find(x);
if (it != ms.end()) ms.erase(it); // 只删除一个 x 必须传迭代器

// 3. map（有序键值表）
map<string, int> mp;
mp["a"] = 1;
if (mp.count("a")) { /* 存在 */ } // 判存在别写 if (mp["a"])，否则会自动插入 0
mp.lower_bound("a");
for (auto& [k, v] : mp) {     // C++17 结构化绑定，按 key 升序遍历
    // ...
}
```

#### 哈希容器（均摊 `O(1)`）：`unordered_set` / `unordered_map`

```cpp
unordered_set<int> us;
unordered_map<int, int> um;

um.reserve(1 << 16);          // 提前预留桶空间，减少 rehash 开销
um[k]++;                      // 计数常用
if (um.count(k)) { /* 存在 */ }
um.erase(k);
```

#### 工具容器：`pair` / `tuple` / `bitset`

```cpp
// pair 与 tuple
pair<int, int> p = {1, 2};
auto [x, y] = p;              // 等价于 p.first, p.second

tuple<int, int, int> tp = {1, 2, 3};
auto [a, b, c] = tp;          // 或 get<0>(tp)

// bitset（定长位集合，位运算与 0/1 背包优化利器）
bitset<1005> bs;              // 长度必须为编译期常量
bs.set(i);                    // 第 i 位置 1（无参全置 1）
bs.reset(i);                  // 第 i 位置 0（无参全置 0）
bs.flip();                    // 按位取反
bs.count();                   // 统计 1 的个数
bs.any(); bs.none();          // 是否存在 1 / 是否全为 0
bs = (bs << k) | bs;          // 支持 &, |, ^, <<, >>
```

#### 高频 STL 算法（`<algorithm>` 与 `<numeric>`）

```cpp
// 1. 排序
sort(a.begin(), a.end());                       // 升序
sort(a.begin(), a.end(), greater<int>());       // 降序
sort(a.begin(), a.end(), [](const auto& x, const auto& y) {
    return x[0] < y[0];                         // 严格弱序，切勿写 <=
});

// 2. 二分查找（要求容器已升序）
int i1 = lower_bound(a.begin(), a.end(), x) - a.begin(); // 第一个 >= x 的下标
int i2 = upper_bound(a.begin(), a.end(), x) - a.begin(); // 第一个 > x 的下标

// 3. 排序去重（离散化标准套路）
sort(a.begin(), a.end());
a.erase(unique(a.begin(), a.end()), a.end());

// 4. 翻转与全排列
reverse(a.begin(), a.end());
do {
    // 遍历字典序全排列（使用前先 sort）
} while (next_permutation(a.begin(), a.end()));

// 5. 极值、求和、填充与数论工具
int mn = *min_element(a.begin(), a.end());
int mx = *max_element(a.begin(), a.end());
long long total = accumulate(a.begin(), a.end(), 0LL); // 初始值写 0LL 防 int 溢出
iota(a.begin(), a.end(), 0);                           // 填充 0, 1, ..., n - 1
int g = gcd(12, 18);                                   // C++17 最大公约数（最小公倍数为 lcm）
int ones = __builtin_popcount(x);                      // 二进制中 1 的个数（long long 用 popcountll）
```

---

### 2.3 Python 刷题常用标准库与高频 API

#### 1. 基础容器与字符串

```python
# list（动态数组 / 栈）
arr = [0] * n
grid = [[0] * m for _ in range(n)]   # 正确的二维数组初始化方式
arr.append(x)                        # 尾插 / 入栈 O(1)
arr.pop()                            # 尾删 / 出栈 O(1)

# dict / set
seen = set()
seen.add(x)
seen.discard(x)                      # 不存在也不会报错（remove 不存在会抛异常）

mp = {}
val = mp.get(k, 0)                   # 安全取值，避免 KeyError

# 字符串高效拼接（字符串不可变，循环内避免 s += ch）
chars = ["a", "b", "c"]
s = "".join(chars)
```

#### 2. `collections`（队列、默认字典、计数器）

```python
from collections import deque, defaultdict, Counter

# deque：BFS 队列与单调队列
q = deque([start])
q.append(x)        # 队尾入队 O(1)
q.appendleft(x)    # 队头入队 O(1)
q.popleft()        # 队头出队 O(1)
q.pop()            # 队尾出队 O(1)

# defaultdict：建邻接表或分组计数无需判空
graph = defaultdict(list)
graph[u].append(v)

# Counter：词频统计与 Top-K
cnt = Counter("abracadabra")
cnt.most_common(2) # [('a', 5), ('b', 2)]
```

#### 3. `heapq`（优先队列 / 堆）

```python
import heapq

# 小根堆（默认）
h = []
heapq.heappush(h, x)       # O(log n)
top = h[0]                 # 查看堆顶 O(1)
mn = heapq.heappop(h)      # 弹出堆顶 O(log n)

nums = [5, 1, 3]
heapq.heapify(nums)        # 原地线性建堆 O(n)

# 大根堆：存入负数，取出时再取负
max_h = []
heapq.heappush(max_h, -x)
mx = -heapq.heappop(max_h)
```

#### 4. `bisect`（有序数组二分）

```python
from bisect import bisect_left, bisect_right

# 要求 a 已升序
i = bisect_left(a, x)   # 第一个 >= x 的下标（等价于 C++ lower_bound）
j = bisect_right(a, x)  # 第一个 > x 的下标（等价于 C++ upper_bound）
```

#### 5. 排序、`functools`、`math` 与 `itertools`

```python
from functools import cache, cmp_to_key
import itertools
import math

# 1. 多关键字排序（先按第 0 项升序，再按第 1 项降序）
intervals.sort(key=lambda x: (x[0], -x[1]))

# 2. 自定义两两比较（如“最大数”拼接题）
nums_str.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else 1))

# 3. 记忆化搜索（递归 DP 神器）
@cache
def dfs(i: int, remain: int) -> int:
    if i == n:
        return 0
    return ...
# 若多组测试数据复用或释放内存，可调用 dfs.cache_clear()

# 4. 数学与迭代工具
INF = math.inf                   # 无穷大
g = math.gcd(12, 18)             # 最大公约数（math.lcm 为最小公倍数）
r = math.isqrt(10**18)           # 精确整数平方根，避免浮点误差
prefix = list(itertools.accumulate(arr, initial=0)) # 一行求前缀和
```

!!! warning "Python 刷题 4 个经典深坑"
    1. **二维数组浅拷贝**：千万不要写 `[[0] * m] * n`，这会让所有行指向同一个列表对象；必须写 `[[0] * m for _ in range(n)]`。
    2. **负数整除方向**：Python 的 `//` 是**向下取整**（`-3 // 2 == -2`），与 C++/Java 的向零取整不同；需要向零取整时写 `int(a / b)`。
    3. **嵌套函数修改外层变量**：在 LeetCode 类方法中写嵌套 `dfs()` 时，修改外层标量变量必须声明 `nonlocal ans`。
    4. **堆中存放不可比较对象**：如合并 K 个链表往 `heapq` 放 `(node.val, node)` 时，遇到相等的 `val` 会继续比较 `node` 导致报错，应存入 `(node.val, idx, node)` 引入唯一 tie-breaker。
