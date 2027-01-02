---
date:
  created: 2026-11-29
  updated: 2026-12-04
tags:
  - Python
---

# Python

系统整理 Python 的基础语法与常规操作、核心数据结构与底层实现、语言核心机制、CPython 运行时与并发异步、工程生态与 Web 实践，以及与其他主流语言的差异速查。

---

## 一、基础语法与常规操作

本节整理语言层面的通用操作、迭代语法、函数参数、控制流与标准库工具（容器类本身的方法与复杂度见第二节）。

### 1.1 循环、惰性迭代器与解包

Python 3 中常见的遍历工具均为**惰性对象 / 迭代器**，不会复制原容器：

| 操作 | 创建 | 完整遍历 | 额外空间 | 说明 |
| :--- | :---: | :---: | :---: | :--- |
| `range(start, stop, step)` | `O(1)` | `O(n)` | `O(1)` | 惰性序列，不实际生成数组 |
| `enumerate(a)` | `O(1)` | `O(n)` | `O(1)` | 按需生成 `(index, value)` |
| `reversed(a)` | `O(1)` | `O(n)` | `O(1)` | 反向迭代器（优于切片 `a[::-1]` 的 `O(n)` 拷贝） |
| `zip(a, b)` | `O(1)` | `O(min(n, m))` | `O(1)` | 按同下标配对，默认以较短序列截断不报错；3.10+ 传 `strict=True` 长度不等抛 `ValueError` |
| `map(f, a)` / `filter(f, a)` | `O(1)` | `O(n)` | `O(1)` | 类似 Java Stream：对每项应用 `f` 转换 / 仅保留 `f(x)` 为真的项（惰性） |
| `d.keys()` / `values()` / `items()` | `O(1)` | `O(n)` | `O(1)` | 字典动态视图，不拷贝数据 |

```python
# 正序带下标
for i, v in enumerate(nums):
    ...

# 倒序（均为 O(1) 额外空间）
for v in reversed(nums):
    ...
for i in range(len(nums) - 1, -1, -1):          # 倒序带下标（推荐）
    v = nums[i]
for i in reversed(range(len(nums))):            # 同上，不易写错边界
    v = nums[i]
for i, v in zip(reversed(range(len(nums))), reversed(nums)):
    ...

# 占位符 _（普通合法变量名，约定表示忽略）
ans, _ = func()
for _ in range(n):
    ...

# 交换与解包
a, b = b, a                             # O(1) 交换，无需临时变量
first, *mid, last = [10, 20, 30, 40]    # first=10, mid=[20, 30], last=40（*mid 打包成新 list，O(n) 时间与空间）
```

!!! warning "倒序带下标的两个常见误用"
    - `reversed(enumerate(nums))` 直接报 `TypeError`（`enumerate` 不可反转）。
    - `enumerate(reversed(nums))` 的下标从 `0` 正序计数，**不是原下标**。

---

### 1.2 推导式、生成器表达式与初始化

```python
# 列表 / 字典 / 集合推导式：立刻生成完整新容器 -> 时间 O(n)，空间 O(n)
squares = [x * x for x in range(10) if x % 2 == 0]
mapping = {k: v for k, v in pairs}
uniq = {x % 3 for x in nums}
grid = [[0] * m for _ in range(n)]

# 生成器表达式：外层用 ()，按需吐元素 -> 时间 O(n)，额外空间 O(1)
total = sum(x * x for x in nums)        # ✅ O(1) 额外空间（等价于普通 for 累加）
bad = sum([x * x for x in nums])        # ❌ 先造长度 n 的临时列表，O(n) 空间
```

**`[0] * n` vs `[0 for _ in range(n)]`**

- 两者理论时空复杂度均为时间 `O(n)`、空间 `O(n)`（无额外临时数组）。
- 填充**不可变元素**（`0`、`False`、`None`、`""`）：用 **`[0] * n`**（底层 C 级指针批量拷贝，更快）。
- 填充**可变对象**（`[]`、`set()`、`{}`）：**必须用推导式** `[[] for _ in range(n)]`，严禁 `[[]] * n`（浅拷贝引用同一对象）。

---

### 1.3 函数参数与 `*` / `**` 打包解包

`/` 左边只能按位置传（3.8+），`*`（或 `*args`）右边必须按关键字传，两者之间普通参数位置/关键字皆可：

```python
# 参数顺序铁律：仅位置参数 (/) -> 普通位置/关键字 -> *args -> 强制关键字 (*) -> **kwargs
def connect(host, /, port=80, *args, timeout=5.0, **kwargs):
    ...

# 调用方式
connect("127.0.0.1", 8080, timeout=3.0, retry=2)
# connect(host="127.0.0.1")  # ❌ '/' 之前的 host 禁止按关键字传参（3.8+）
# connect("127.0.0.1", 8080, 3.0)  # 3.0 会进入 *args；若无 *args 仅用光杆 '*' 则报错

# 解包传参与容器合并
func(*pos_list, **cfg_dict)     # 序列拆位置参数，字典拆关键字参数
merged_list = [0, *a, *b]       # O(len(a) + len(b))
merged_dict = {**d1, **d2}      # 后者覆盖前者同名键，O(len(d1) + len(d2))
```

| 符号 | 作用对象 | 接收端（`def` 定义 / 赋值左边：打包） | 提供端（调用 / 字面量：解包） |
| :--- | :--- | :--- | :--- |
| **`*`** | 序列 / 位置参数 | `def f(*args)` 收成 `tuple`；`a, *mid = nums` 收成 `list` | `f(*lst)`、`[0, *a, *b]` |
| **`**`** | 字典 / 关键字参数 | `def f(**kwargs)` 收成 `dict` | `f(**d)`、`{**d1, **d2}` |

> 另：两数之间 `a ** b` 表示幂运算（如 `2 ** 10 == 1024`、`10 ** 9 + 7`）。

---

### 1.4 切片、拼接、字符串与成员判断

| 操作 | 时间复杂度 | 额外空间 | 说明 |
| :--- | :---: | :---: | :--- |
| 负索引 `a[-1]` / `a[-k]` | `O(1)` | `O(1)` | 从末尾倒数取值 |
| 切片 `a[l:r]` / `a[::-1]` / `a[:]` | **`O(k)`** | **`O(k)`** | 拷贝长度 `k` 的新对象；越界自动截断不报错；递归中别传 `a[1:]`，改传下标 |
| 列表拼接 `a = a + b` | **`O(n + m)`** | **`O(n + m)`** | 新建并拷贝两边，循环内写退化为 `O(n²)` |
| 列表原地追加 `a += b` | **`O(m)`** | `O(1)`（除 `a` 自身增长） | 等价于 `a.extend(b)`，不拷贝旧 `a` |
| 字符串拼接 `s += c` | 单次 **`O(len(s) + len(c))`** | `O(len(s) + len(c))` | 字符串不可变，循环 `n` 次最坏 `O(n²)`；应收集到列表再 `"".join(parts)`（总 `O(总长)`） |
| 重复 `seq * k` | `O(len(seq) * k)` | `O(len(seq) * k)` | 如 `"ab" * 3 == "ababab"` |
| 成员判断 `x in seq` | 取决于容器 | `O(1)` | `list` / `tuple` / `str` 为 **`O(n)`**；`set` / `dict` 为平均 **`O(1)`** |

```python
# 常用字符串操作与 f-string（格式迷你语言与 C++20 std::format 基本一致）
f"{name}: {score:.2f}"          # 保留两位小数；常用 f"{7:05d}" 补零、f"{10:08b}" 二进制、f"{10000:,}" 千分位
f"{x=}, {len(arr)=}"            # ✨ 3.8+ 调试神器，输出 "x=10, len(arr)=3"
s.split()                       # 按任意空白切分并去首尾空串；s.split(",") 按逗号精确切
s.strip()                       # 去除首尾空白；removeprefix / removesuffix（3.9+）精确去前后缀
s.endswith((".py", ".md"))      # startswith / endswith 支持传元组批量匹配
s.find("ab")                    # 找不到返回 -1（s.index 找不到会抛 ValueError）
ord("a"), chr(97)               # 字符 <-> Unicode 码点互转
```

---

### 1.5 特色控制流语法

```python
# 1. for / while ... else：循环正常结束且【未触发 break】才执行 else
for x in nums:
    if x == target:
        break
else:
    print("未找到")

# 2. with / async with：自动管理资源生命周期（文件、锁、HTTP 会话）
with open("data.txt", encoding="utf-8") as f:
    content = f.read()

# 3. try / except / else / finally + 异常链
try:
    res = parse(raw)
except (ValueError, KeyError) as e:     # 捕获多种异常必须加括号
    raise RuntimeError("parse failed") from e
else:
    save(res)                           # 仅在 try 无异常时执行
finally:
    cleanup()                           # 无论是否异常都会执行

# 4. match ... case 结构化模式匹配（✨ Python 3.10+）
match event:
    case {"type": "tool_call", "name": name, "args": args}:
        run_tool(name, args)
    case ["quit" | "exit"]:
        stop()
    case _:
        pass
```

---

### 1.6 常用内置函数、排序与标准库工具

#### 1. 高频内置函数与语法

| 函数 / 语法 | 复杂度 | 要点 |
| :--- | :---: | :--- |
| `len(x)` | **`O(1)`** | 所有内置/标准容器均直接读长度字段；惰性迭代器不支持 `len()` |
| `any(it)` / `all(it)` | 最坏 `O(n)` / 空间 `O(1)` | 逻辑 `OR` / `AND`，**支持短路**；空序列 `any([])` 为 `False`，`all([])` 为 `True` |
| `min(...)` / `max(...)` | `O(n)` / 空间 `O(1)` | 支持多参数 `min(a, b, c)` 或可迭代对象 `min(nums, key=..., default=0)` |
| `sum(it, start=0)` | `O(n)` / 空间 `O(1)` | 数值求和（勿用于拼接列表或字符串） |
| `divmod(a, b)` | `O(1)` | 一次返回 `(a // b, a % b)` |
| `pow(a, b, mod)` | **`O(log b)`** | 内置快速幂取模；`pow(a, -1, mod)`（**3.8+**）直接求模逆元 |
| `isinstance(x, (int, float))` | `O(1)` | 类型判断（支持继承关系与元组多类型，3.10+ 支持 `int \| float`） |
| `getattr` / `setattr` / `hasattr` | `O(1)` | 按属性名字符串动态反射读写 |
| `list(it)` / `set(it)` / `tuple(it)` | `O(n)` / 空间 `O(n)` | 仅接收 **0 或 1 个可迭代对象**（不能写 `list(5, 6)`，字面量直接 `[5, 6]`、`{5, 6}`） |
| `print(*objs, sep=" ", end="\n", flush=False)` | `O(输出长)` | `print(*arr)` 空格拼接输出；`flush=True` 实时刷新缓冲（流式打印常用） |
| `0 <= x < n` / `a if c else b` / `:=` | `O(1)` | 链式比较（`x` 只算一次）、三元表达式、海象运算符 `:=`（**3.8+**） |

#### 2. 排序：`lst.sort()` 与 `sorted()`（Timsort）

两者底层均为 **Timsort**（小段二分插入排序 + 有序段归并排序，Python 3.11+ 栈合并策略升级为 **Powersort**，**稳定排序**）：

| 维度 | `lst.sort(key=..., reverse=...)` | `sorted(it, key=..., reverse=...)` |
| :--- | :--- | :--- |
| 适用对象与返回 | 仅 `list`，原地修改返回 `None` | 任意可迭代对象，返回新 `list` |
| 时间复杂度 | 平均 / 最坏 **`O(n log n)`**，最好 **`O(n)`**（已有序或严格逆序） | 同左 |
| 辅助空间 | 最坏 / 平均 **`O(n)`**（较短段归并缓冲最多 `n/2`），最好 **`O(1)`**（已有序 / 逆序 / 极短） | 至少 **`O(n)`**（含新列表） |

```python
intervals.sort(key=lambda x: (x[0], -x[1]))   # 多关键字：先升序、再降序

from functools import cmp_to_key
nums_str.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
```

#### 3. 常用标准库工具与现代类型标注

| 模块与 API | 引入版本 | 复杂度 / 用途 |
| :--- | :---: | :--- |
| `math.inf` / `isqrt` / `comb` / `perm` | 3.5 / **3.8** | 无穷大、精确整数开方、组合数、排列数 |
| `math.gcd(*args)` / `math.lcm(*args)` | **3.9** | 多参数最大公约数 / 最小公倍数 |
| `int.bit_count()` | **3.10** | 二进制中 `1` 的个数 |
| `functools.cache` / `partial` / `wraps` | `cache` **3.9** | 无上限记忆化、偏函数固定参数、保留装饰器原函数元信息 |
| `bisect.bisect_left(a, x, key=...)` | `key=` **3.10** | 有序数组二分找第一个 `>= x`（`bisect_right` 找 `> x`），`O(log n)` |
| `itertools.accumulate` / `pairwise` / `batched` | 3.8 / **3.10** / **3.12** | 前缀和、相邻两两配对、固定大小分批（均惰性） |
| `itertools.product` / `permutations` / `combinations` / `chain` / `islice` / `groupby` | 标准内置 | 笛卡尔积、全排列、组合、串接迭代器、惰性切片、相邻分组（均惰性） |
| `pathlib.Path` / `json.loads` / `json.dumps` | 3.4 / 内置 | 现代跨平台路径操作（`Path("a") / "b.txt"`）、JSON 编解码 |
| 现代 Type Hints：`list[int]`、`int \| None`、`def f[T](x: T) -> T:` | **3.9** / **3.10** / **3.12** | 内置泛型、联合类型替代 `Optional`、新泛型语法；常用 `TypedDict`、`Literal`、`Protocol`、`Callable` |
| 延迟注解求值（PEP 649/749）与模板字符串 `t"..."`（PEP 750） | **3.14** | 类型注解默认延迟求值（告别 `from __future__ import annotations` 并加速导入）；`t-strings` 生成结构化模板防注入 |

---

## 二、核心数据结构与底层实现

### 2.1 总览

| 数据结构 | Python 实现 | 底层结构 | 核心操作时间复杂度 | 空间 |
| :--- | :--- | :--- | :--- | :---: |
| 动态数组 | `list` | 动态 C 指针数组（过量分配） | 随机访问 `O(1)`；尾插删均摊 `O(1)`；头/中插删 `O(n)` | `O(n)` |
| 不可变序列 | `tuple` | 定长 C 指针数组 | 随机访问 `O(1)`；全元素可哈希时可作键 | `O(n)` |
| 文本 / 字节串 | `str` / `bytes` / `bytearray` | 紧凑 Unicode / 字节数组 | 随机访问 `O(1)`；`bytearray` 支持原地改与尾插 `O(1)` | `O(n)` |
| 栈（LIFO） | `list` | 动态指针数组 | `append` / `pop` / `[-1]` 全 `O(1)` | `O(n)` |
| 双端队列 | `collections.deque` | 64 指针块组成的双向链表 | 两端插删与首尾访问全 `O(1)`；中间索引 `O(n)` | `O(n)` |
| 堆 / 优先队列 | `heapq`（工具模块） | 二叉堆（复用普通 `list`） | 建堆 `O(n)`；插删 `O(log n)`；看堆顶 `O(1)` | `O(n)` |
| 哈希表 | `dict` / `defaultdict` / `Counter` | 紧凑开放寻址哈希表（3.6+） | 增删改查均摊 `O(1)`（3.7+ 保序） | `O(n)` |
| 顺序淘汰映射 | `collections.OrderedDict` | 哈希表 + 双向链表 | `move_to_end` / `popitem(last=False)` 均 `O(1)` | `O(n)` |
| 哈希集合 | `set` / `frozenset` | 单张开放寻址哈希表（无序） | 增删查均摊 `O(1)` | `O(n)` |
| 结构化数据 | `@dataclass` / `NamedTuple` / `Pydantic` | 类实例 / 元组 | 属性访问 `O(1)` | `O(字段数)` |
| 有序集合 | 第三方 `sortedcontainers.SortedList` | 分块有序列表 + 索引树 | 增删查与下标访问按 `O(log n)` 计 | `O(n)` |

---

### 2.2 序列与字节：`list`、`tuple`、`str` / `bytes` / `bytearray`

- **`list` 底层**：存放 `PyObject*` 的动态数组（类似 C++ `vector`），扩容采用过量分配策略（约按 `~1.125x` 增长），因此尾部 `append`/`pop` 均摊 `O(1)`，而头部/中间 `insert`/`pop(i)` 需搬移后续指针为 `O(n)`。
- **`tuple`**：不可变序列，比 `list` 更省内存。其「不可变」仅指**每个槽位的引用指向与 `tuple` 长度不能变**，不限制里面装什么对象（可装可变对象并改其内部）；`hash(tuple)` 会**递归混合各元素的 `hash(x)`**，因此只要任意嵌套深处含不可哈希对象（如 `hash((1, (2, [3])))` 递归到 `hash([3])`），会抛 `TypeError: unhashable type`，则不能作 `dict` 键或 `set` 元素。
- **`str` / `bytes` / `bytearray`**：
  - `str` 为不可变 Unicode 字符序列；`bytes` 为不可变字节序列（网络/文件二进制 IO）；通过 `s.encode("utf-8")` 与 `b.decode("utf-8")` 互转。
  - `bytearray` 是**可变**字节数组，支持原地修改 `ba[i] = 65` 和 `O(1)` 尾插，适合流式协议缓冲拼接。

```python
a = [1, 2, 3]
a.append(4); a.pop()         # 尾部增删，均摊 O(1)
a.extend([5, 6])             # 原地追加，O(k)
a.reverse()                  # 原地反转，O(n) 时间 / O(1) 额外空间
# O(n) 操作：a.insert(i, x)、a.pop(i)、del a[i]、x in a、a.index(x)、a.remove(x)

single = (1,)                # 单元素元组必须加逗号
buf = bytearray(b"abc")      # 可变字节数组
buf.extend(b"def")
```

---

### 2.3 栈、双端队列与并发队列

- **单线程栈**：直接用 `list`（`append` / `pop` / `st[-1]` 全 `O(1)`）。
- **单线程队列 / 双端队列**：用 `collections.deque`（底层为每块 64 个指针的双向链表，头尾 `O(1)`，但中间按索引 `dq[i]` 为 `O(n)`）：
  ```python
  from collections import deque

  q = deque([1, 2], maxlen=5)   # 可选 maxlen：超长自动从另一端淘汰
  q.append(3); q.appendleft(0)  # 两端入队 O(1)
  q.popleft(); q.pop()          # 两端出队 O(1)（勿用 list.pop(0)）
  q.rotate(k)                   # 右旋 k 步（负数左旋），O(k)
  ```
- **并发队列场景区分**：
  - 单线程 → `collections.deque`（最快，无锁）
  - 多线程阻塞通信 → `queue.Queue` / `queue.PriorityQueue`（内部带线程锁）
  - 异步协程通信 → `asyncio.Queue`（支持 `await q.put()` / `await q.get()`，非线程安全）

---

### 2.4 堆 / 优先队列：`heapq`

`heapq` 是**直接操作普通 `list` 的工具函数模块**，不是类（`import heapq` 需写 `heapq.heappush`；`from heapq import *` 直接写 `heappush`）。

#### 1. 小顶堆 API（全版本通用）

| API | 作用 | 时间 | 额外空间 | 说明 |
| :--- | :--- | :---: | :---: | :--- |
| `h[0]` | 查看堆顶最小值 | **`O(1)`** | `O(1)` | 直接取下标 `0` |
| `heapify(h)` | 原地建成小顶堆 | **`O(n)`** | `O(1)` | 线性建堆，非 `O(n log n)` |
| `heappush(h, x)` | 压入 `x` | `O(log n)` | `O(1)` | — |
| `heappop(h)` | 弹出并返回最小值 | `O(log n)` | `O(1)` | 空堆抛 `IndexError` |
| `heappushpop(h, x)` | **先压 `x` 再弹最小** | `O(log n)` | `O(1)` | 比分开调快；空堆安全返回 `x` |
| `heapreplace(h, x)` | **先弹最小再压 `x`** | `O(log n)` | `O(1)` | 必弹原堆顶；空堆抛 `IndexError` |
| `nlargest(k, a)` / `nsmallest(k, a)` | 取前 `k` 大 / 小 | **`O(n log k)`** | `O(k)` | 内部维护大小为 `k` 的堆；支持 `key=` |
| `merge(*iters)` | 合并 `K` 个**各自有序**序列 | **`O(K + N + N log K)`**（常规 `O(N log K)`） | **`O(K)`** | 惰性迭代器；`N` 为 `K` 个序列元素总和 |

??? info "展开查看 `heapq.merge(*iters)` 原理与用法"
    - **传参**：`heapq.merge(a, b, c)`；二维列表用 `*` 解包 `heapq.merge(*lists)`；降序传 `reverse=True`。
    - **前提**：每个输入序列**自身必须已有序**。
    - **原理**：只维护大小最多为 `K` 的堆，每个序列放 1 个排头兵 `[value, order, next_fn]`；每吐 1 个元素通过绑定迭代器 `O(1)` 取下一个元素并 `heapreplace`（`O(log K)`）。
    - **复杂度**：创建 `O(1)`；只取前 `m` 个为 `O(K + m log K)`；全吐完严格为 `O(K + N + N log K)`（覆盖 `N = 0` 与 `K = 1` 边界），常规 `K ≥ 2` 非空即 `O(N log K)`，额外空间 `O(K)`。

#### 2. 最大堆 API（✨ **Python 3.14 新增**）

Python 3.14（2025 年 10 月）正式公开 5 个最大堆函数（3.13 及以前无公开接口，仅有私有的 `_heapify_max` / `_heappop_max` / `_heapreplace_max`，且无 `_heappush_max`）：
- `heapify_max(h)`（`O(n)`）、`heappush_max(h, x)`、`heappop_max(h)`、`heappushpop_max(h, x)`、`heapreplace_max(h, x)`（均 `O(log n)`）。
- **低版本（≤ 3.13）通用写法**：压入相反数 `-x`，取出或看 `h[0]` 时再取负。

??? info "展开查看对顶堆模板（通用写法 vs Python 3.14+）"
    ```python
    import heapq

    # 通用写法（全版本兼容：最大堆存 -num）
    class MedianFinder:
        def __init__(self):
            self.left = []   # 较小一半（存负数模拟最大堆）
            self.right = []  # 较大一半（最小堆）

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
    # Python 3.14+ 写法
    from heapq import heappush, heappush_max, heappushpop, heappushpop_max

    class MedianFinder314:
        def __init__(self):
            self.left = []   # 最大堆
            self.right = []  # 最小堆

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

### 2.5 哈希表：`dict` / `defaultdict` / `Counter` / `OrderedDict` / `ChainMap`

- **`dict` 底层实现**：
  - **冲突解决**：开放寻址法 + 伪随机探测（`j = (5 * j + 1 + perturb) & mask`，每步 `perturb >>= 5` 混入高位哈希减少聚集）。
  - **Compact Dict（3.6+ 实现，3.7+ 进规范）**：拆分为**稀疏索引表 `indices`**（仅存下标，1~8 字节）和按插入顺序紧密排列的**稠密条目表 `entries`**（存 `(hash, key, value)`），既省约 20%~25% 内存，又天然保证**按插入顺序有序**。
  - **删除墓碑 `DUMMY (-2)`**：删除键时不能直接将 `indices` 置空（会打断后续冲突元素的探测链导致查不到），而是写入 `DUMMY` 标记并释放条目引用；查询遇 `DUMMY` 继续探测，插入可复用 `indices` 槽位（新条目仍追加到 `entries` 末尾保序），下次 resize 时彻底清除。
  - **扩容**：装载因子（含 `DUMMY`）达 **`2/3`** 时触发重哈希，新容量按有效键数重新计算（通常取 `>= 3 * used` 的最小 2 的幂）。
- 单键增删改查均摊 **`O(1)`**（最坏哈希冲突 `O(n)`），空间 `O(n)`。

```python
from collections import defaultdict, Counter, OrderedDict, ChainMap

# 1. dict（3.7+ 保序；3.9+ 支持 | 与 |= 合并）
d = dict(zip(["a", "b"], [1, 2]))     # 也支持 {}、{"a": 1}、dict(a=1)、dict.fromkeys(keys, 0)（勿传 [] 防共享）
d.get(k, 0)                           # 安全取值（不改 d）；注意 get / setdefault / pop 均仅位置参数，禁写 default=0！
d.setdefault(k, []).append(x)         # 缺失时写入默认值并返回
d.update({"b": 20, "c": 3})           # 原地覆盖/新增，返回 None（支持字典、二元组序列或关键字参数）
d.pop(k, None); d.popitem()           # pop 不传备选值且缺失抛 KeyError；popitem 弹最后插入项（LIFO）
d.copy(); d.clear()                   # copy 为浅拷贝 O(n)；d1 == d2 按内容比、与插入顺序无关 O(n)
merged = d1 | d2                      # 3.9+ 返回新字典 O(n + m)；d1 |= d2 原地更新 O(m)
# 动态视图 d.keys() / values() / items() 创建均为 O(1) 空间；d.keys() 支持集合运算 & | - ^；3.8+ 支持 reversed(d)

# 2. defaultdict（继承 dict，重写 __missing__：读缺失键自动调工厂写入字典并返回）
graph = defaultdict(list)             # 传函数对象，别写 list()
graph[u].append(v)                    # ⚠️ 判存在用 if k in graph，勿写 if graph[k]（会误插空值；get 不触发 __missing__）

# 3. Counter（继承 dict，重写 __missing__ 返回 0 但【不写入字典】，与 defaultdict(int) 不同）
cnt = Counter(nums)                   # O(n) 时间，O(m) 空间
cnt.most_common(k)                    # 底层 heapq.nlargest，O(m log k)
cnt.update(other)                     # 累加频次（非覆盖）；手动 cnt[k] -= 1 减到 0 不自动删键，用 +cnt 清理 <= 0 的项
# 支持 c1 + c2、c1 - c2（只留正数）、c1 & c2、c1 | c2，均 O(m1 + m2)
cnt.total()                           # ✨ 3.10+ 总计数和 O(m)
need <= window                        # ✨ 3.10+ 频次逐项包含比较 O(m)

# 4. OrderedDict（哈希表 + 双向链表）
od = OrderedDict()
od.move_to_end(k, last=True)          # O(1) 移至尾部（last=False 移至头部）
od.popitem(last=False)                # O(1) 弹出最早头部项（FIFO）
# 与 3.7+ dict 的 3 点差异：支持 move_to_end、支持 FIFO popitem(last=False)、== 比较区分顺序（代价是额外双向链表内存）

# 5. ChainMap（非 dict 子类，零拷贝多层视图 O(1) 创建）
cfg = ChainMap(cli_args, env_vars, defaults)  # 读从左到右查 O(层数)；写/删只改第一层 cli_args
```

---

### 2.6 哈希集合：`set` 与 `frozenset`

- **底层实现（高频陷阱）**：`dict` 在 3.7+ 已保序，但 **`set` 依然无序**（底层为单张开放寻址表，每槽存 `(hash, key*)`，未拆两表，不支持 `reversed`）；冲突采用**短距离线性探测（9 槽利用缓存局部性）+ 伪随机探测**，删除同样用 `dummy` 墓碑，装载因子约 **`3/5`（60%）** 触发扩容。
- `set(...)` / `frozenset(...)` 只接收 **0 或 1 个可迭代对象**，且内部元素均须可哈希。
- `set` 与 `frozenset` 可直接混合做比较（`==`、`!=`、`<`、`<=`、`>`、`>=`）与集合运算（`&`、`|`、`-`、`^`），运算结果的容器类型跟随左边操作数（如 `s | fs` 返回 `set`，`fs | s` 返回 `frozenset`）。

```python
s = set()          # 空集合必须用 set()（{} 是空字典）
s2 = {1, 2, 3}
s.add(x)           # 均摊 O(1)
s.discard(x)       # 删除，不存在不报错（推荐），均摊 O(1)
s.remove(x)        # 删除，不存在抛 KeyError，均摊 O(1)
x in s             # 均摊 O(1)

# 集合运算：交集 a & b O(min(|a|, |b|))；并集 a | b O(|a| + |b|)；
#          差集 a - b（a 有 b 无）O(|a|)；对称差 a ^ b（并集减交集）O(|a| + |b|)
# 集合比较（额外空间均 O(1)）：
#   a == b / a != b：长度不等 O(1)，相等平均 O(|a|)
#   < / <= / > / >=：按包含关系比较，互不包含（如 {1,2,3,4} 与 {2,3,-1,0}）全为 False；
#                   a <= b / a < b 为 O(|a|)，a >= b / a > b 为 O(|b|)
fs = frozenset([1, 2])   # 不可变集合，可哈希作键
```

!!! note "哈希表键与哈希集合元素的可哈希规则总结"
    - **只接受可哈希（hashable）对象**：所有内置与标准库可变容器（`list`、`dict`、`set`、`bytearray`、`deque` 等）均显式禁用哈希（`__hash__ = None`），调用 `hash(...)` 直接抛 `TypeError: unhashable type`，不可作 `dict` 键或放入 `set` / `frozenset`。
    - **唯一可放入的“可变对象”**：可哈希的自定义类实例（默认按 `id()` 算哈希，不受属性修改影响）。
    - **重写 `__eq__` 未重写 `__hash__` 坑**：Python 会自动将 `__hash__` 置为 `None`（变不可哈希），以防出现 `a == b` 但 `hash(a) != hash(b)` 破坏哈希契约导致查找失效或去重错乱。

---

### 2.7 结构化数据容器与有序集合替代

#### 1. `@dataclass`、`NamedTuple` 与 `StrEnum`

```python
from dataclasses import dataclass, field
from enum import StrEnum
from typing import NamedTuple

# @dataclass（3.7+；slots=True 与 kw_only=True 为 3.10+）：自动生成 __init__/__repr__/__eq__
@dataclass(slots=True)
class ToolResult:
    name: str
    ok: bool = True
    items: list[str] = field(default_factory=list)   # 可变默认值必须用 default_factory

# NamedTuple：轻量不可变具名元组，支持按名和下标访问、可哈希
class Point(NamedTuple):
    x: int
    y: int

# StrEnum（✨ 3.11+）：枚举成员同时是 str，JSON 序列化无需额外转换
class Role(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
```

> `dataclass` 仅消除样板代码、不做运行期校验；需要运行期强校验与 JSON Schema 生成时使用 **Pydantic v2**（见 `5.2`）。

#### 2. 有序集合（平衡树替代）

Python 标准库无红黑树（无 `TreeSet` / `TreeMap` / `std::set`）：
- **`bisect` + 有序 `list`**：二分查找 `O(log n)`，但 `insort` 插入为 `O(n)`。
- **堆 + 懒删除**：哈希表记录待删计数，弹出堆顶时跳过已删元素，均摊 `O(log n)`（纯标准库）。
- **`sortedcontainers.SortedList`**（第三方库）：`add` / `remove` / `discard` / `bisect_left` 及下标访问 `sl[i]` 均按 **`O(log n)`** 计，`len(sl)` 为 `O(1)`，空间 `O(n)`。

---

## 三、语言核心机制

### 3.1 作用域（LEGB）、闭包与 `nonlocal`

1. **LEGB 变量查找顺序**（从内向外逐层查找）：
   **L（Local）** 当前函数内部 → **E（Enclosing）** 外层嵌套函数 → **G（Global）** 模块顶层 → **B（Built-in）** 内置命名空间（`len`、`int`、`Exception`）。
2. **无块级作用域（`for` / `if` / `while` / `with` / `try`）**：
   - Python 只有 **`def`、`class`、模块文件、推导式 `[...]`** 会创建新作用域。
   - **变量覆盖**：`for k, v in cnt.items():` 会直接覆盖外层同名参数 `k`。
   - **`UnboundLocalError`**：`if / elif / else` 和 `try / except / finally` **不隔离作用域**；只要编译期在函数内看到 `x = ...` 就先占局部空槽，运行时没经过赋值分支去读 `x` 便报 `UnboundLocalError`（特例：`except Exception as e:` 离开块后自动删除 `e`）。
3. **`global` vs `nonlocal`（嵌套函数赋值规则）**：
   - `global x` 绑定模块级全局变量；`nonlocal x` 绑定最近外层嵌套函数变量。
   - **核心判定规则**：只要内部函数**对裸变量名本身执行赋值（`=`、`+=`、`-=` 等，包括 `lst += [3]`）**，编译器即视为内部新局部变量，先读后写报 `UnboundLocalError`，**必须声明 `nonlocal x`**；仅修改对象内部状态（`lst.append(1)`、`lst[0] = 9`、`d[k] = v`、`self.ans += 1`）**无需 `nonlocal`**。
4. **闭包与循环延迟绑定坑**：
   - 闭包本质：内层函数捕获的外层自由变量封装在 `cell` 对象中，保存在内层函数的 `__closure__` 属性里继续存活。
   - **延迟绑定坑**：循环中所有 `lambda` / 嵌套函数共享同一个循环变量绑定，调用时才取值：
     ```python
     funcs = [lambda: i for i in range(3)]          # ❌ 调用全部返回 2
     funcs = [lambda i=i: i for i in range(3)]      # ✅ 用默认参数捕获当前值 -> 0, 1, 2
     ```

---

### 3.2 面向对象与魔术方法

#### 1. `self`、类属性与实例属性

- **显式 `self.`**：方法内读写成员变量必须带 `self.`；漏写赋值变成新建局部变量，漏写读取报 `NameError`。
- **类属性 vs 实例属性**：写在 `class` 体（`__init__` 外）的变量是**类属性**（相当于 `static`），所有实例共享同一份，可变对象会在多实例间残留脏数据；实例属性应在 `__init__` 中用 `self.x = ...` 初始化（也可在普通方法内动态挂载 `self.x = ...`）。

#### 2. 生命周期与高频魔术方法

| 机制 | 作用与核心细节 |
| :--- | :--- |
| `__new__(cls, *args, **kwargs)` | **创建并返回实例对象**（先于 `__init__` 执行）；用于单例模式或继承不可变内置类型（`int`/`str`/`tuple`） |
| `__init__(self, *args, **kwargs)` | **初始化已创建的实例**（必须返回 `None`） |
| `__slots__ = ("x", "y")` | 声明属性白名单，**禁用实例 `__dict__`**，大幅降低海量小对象内存占用并加速属性访问（禁止动态挂未声明属性） |
| `__call__(self, *args, **kwargs)` | 让实例像函数一样被调用 `obj(...)` |
| `__repr__` vs `__str__` | `__repr__` 面向开发者调试；`__str__` 面向用户展示（未定义时回退到 `__repr__`） |
| `__eq__` 与 `__hash__` | 重写 `__eq__` 后 Python 自动将 `__hash__` 置为 `None`，需同步重写 `__hash__` 保证 `a == b ⇒ hash(a) == hash(b)` |
| `@property` | 将方法伪装成属性读写（配合 `@x.setter` 做校验），对标 Java getter/setter |
| `_x` 与 `__x` 访问控制 | Python 无真正 `private`：单下划线 `_x` 为约定私有；双下划线 `__x` 触发**名字改写（Name Mangling）**变为 `_ClassName__x` 防子类命名冲突 |

#### 3. 三种方法、多继承 MRO 与接口抽象

- **实例方法**（`self`）、**`@classmethod`**（绑定类 `cls`，用于多态工厂方法如 `User.from_json`）、**`@staticmethod`**（无绑定工具函数）。
- **MRO（C3 线性化算法）**：保证「子类先于父类、同级保持声明顺序、单调一致」，通过 `Cls.__mro__` 查看；`super()` 按**运行时实例类的 MRO 链**顺延委托，确保菱形继承公共基类只初始化一次。
- **接口抽象**：强继承约束用 `abc.ABC` + `@abstractmethod`；静态鸭子类型契约优先用 `typing.Protocol`（无需显式继承）。
- **元类（`metaclass`）**：一切皆对象，类本身也是元类的实例（默认元类为 `type`）；通过继承 `type` 重写 `__new__` / `__init__` 可拦截并动态加工类的创建过程（常见于 Pydantic、ORM 自动解析字段与注册类）。

??? info "展开查看 `__new__` 线程安全单例与 MRO 示例"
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

    # 菱形继承 MRO：D -> B -> C -> A -> object
    class A: ...
    class B(A): ...
    class C(A): ...
    class D(B, C): ...
    print(D.__mro__)
    ```

---

### 3.3 装饰器、迭代器协议（`yield`）与上下文管理器

#### 1. 装饰器（Decorator）

- **本质**：**闭包 + 高阶函数**（`@dec` 等价于 `f = dec(f)`）。
- **必写 `@functools.wraps(func)`**：复制原函数的 `__name__`、`__doc__`、`__annotations__`、`__wrapped__`（否则 FastAPI 路由签名、文档与调试栈会错乱）。
- **类装饰器与叠加顺序**：实现 `__call__` 的类也可充当带状态的**类装饰器**；多个装饰器叠加时**自下而上包装、自上而下执行**（`@d1` 在 `@d2` 上方等价于 `f = d1(d2(f))`）。

??? info "展开查看带参异步重试装饰器模板"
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

#### 2. 迭代器协议与生成器（`yield`）

- **可迭代对象（Iterable）**：实现 `__iter__()` 返回迭代器，可多次遍历。
- **迭代器（Iterator）**：实现 `__iter__()`（返回 `self`）与 `__next__()`（耗尽抛 `StopIteration`），只能消费一次。
- **生成器（Generator）**：含 `yield` 的函数调用时不立即运行，返回生成器对象；每次 `next()` 推进到下一个 `yield` 并**冻结局部变量与指令位置**；`yield from sub_gen` 委托子生成器直接透传值与异常。异步场景对应 `__aiter__` / `__anext__` 与 `async def ... yield`（配合 `async for`）。
- **按需计算本质**：「算法支持分步推进 + 保存中间状态」；不用 `yield` 也能手写带状态成员的迭代器类，`yield` 是自动编译状态机的语法糖。

#### 3. 上下文管理器（`with` / `async with`）

- **类协议**：同步 `__enter__` / `__exit__(exc_type, exc_val, exc_tb)`（返回 `True` 会抑制异常）；异步 `__aenter__` / `__aexit__`。
- **函数简写（最常用）**：`@contextlib.contextmanager` / `@contextlib.asynccontextmanager` + `try ... yield ... finally`：
  ```python
  from contextlib import asynccontextmanager

  @asynccontextmanager
  async def managed_client():
      client = AsyncClient()
      try:
          yield client          # 进入 async with 时交出资源
      finally:
          await client.aclose() # 退出块时无论是否异常都确保释放
  ```

---

### 3.4 传参机制、可变默认参数与深浅拷贝

- **对象引用传递（Pass-by-Object-Reference）**：传参传入对象引用的拷贝——函数内原地修改可变对象会影响外部，但**重新赋值 `arg = ...` 不会影响外部**。
- **可变默认参数坑**：`def f(x, path=[]):` 中的 `[]` **只在 `def` 定义时创建一次**，多次不传参调用会共享残留数据；正确做法默认写 `None`，函数内再 `if path is None: path = []`。
- **浅拷贝 vs 深拷贝**：

| 方式 | 原理 | 典型坑与注意 |
| :--- | :--- | :--- |
| 赋值 `b = a` / 链式 `a = b = []` | 仅复制引用 | 指向同一对象（`id(a) == id(b)`），互相影响 |
| 浅拷贝 `copy.copy(a)` / `a[:]` / `a.copy()` | 新建外层容器，内层共享引用 | 二维数组严禁 `[[0] * m] * n`（应用推导式）；回溯保存路径需写 `res.append(path[:])` |
| 深拷贝 `copy.deepcopy(a)` | 递归拷贝所有层级可变对象 | 内部维护 **`memo` 字典**（`id(obj) -> copy`），防止循环引用导致无限递归 |

---

## 四、运行时底层：CPython、内存、GIL 与并发异步

### 4.1 CPython 执行模型与字节码

- **语言规范 vs 解释器**：Python 是语言规范，官方默认实现是 C 语言编写的 **CPython**；其他常见实现包括 **PyPy**（自带 JIT，纯 Python 循环快数倍，但部分 C 扩展生态受限）、**Cython**（编译为 C 扩展）。
- **执行链路（类比 JVM）**：
  ```text
  .py 源码 ──▶ 词法/语法分析 ──▶ AST ──▶ 编译为字节码 (PyCodeObject，缓存至 __pycache__/*.pyc)
                                                   │
                                                   ▼
                               CPython 虚拟机 (PVM，基于操作数栈的解释循环) 逐条执行字节码
  ```
  - `.pyc` 仅缓存编译后的字节码以加速模块加载，**不提升运行时执行速度**；可用标准库 `dis.dis(func)` 反汇编查看函数的真实字节码。
- **字节码与对象模型关键结论**：
  - **`LOAD_FAST` vs `LOAD_GLOBAL`**：函数内局部变量编译为按槽位数组下标直接寻址（`LOAD_FAST`），模块全局变量需走字典哈希查找（`LOAD_GLOBAL`）——因此**热循环放进函数内比放模块顶层明显更快**；闭包自由变量则走 `LOAD_DEREF` 读取 `cell` 对象。
  - **静态局部变量判定**：编译字节码阶段只要看到函数体内对裸变量名有 `STORE_FAST`（赋值），就将其固定为局部槽位（这正是未声明 `nonlocal` 时触发 `UnboundLocalError` 的底层原因）。
  - **一切皆 `PyObject`（动态强类型）**：变量名本身无类型、只是指向对象的引用标签（运行时动态绑定，可随时重绑到不同类型），但对象本身类型严格、不做隐式类型转换（如 `"a" + 1` 抛 `TypeError`，区别于 JS 弱类型）；每个对象头部都带 `ob_refcnt`（引用计数）和 `ob_type`（类型指针），64 位下一个普通 `int` 至少占 **28 字节**。
- **CPython 现代性能演进**：
  - **Python 3.11+（PEP 659 自适应特化解释器）**：运行时观测热点字节码类型，动态替换为类型特化指令（如 `BINARY_OP_ADD_INT`），显著提速；
  - **Python 3.13 / 3.14（PEP 744 Copy-and-Patch JIT）**：引入实验性内置 JIT 编译器，将热点微操作序列拼装为本地机器码。

---

### 4.2 内存管理、垃圾回收（GC）与性能排查

#### 1. 三位一体的回收机制与底层优化

1. **引用计数（主机制）**：每个 `PyObject` 头部维护 `ob_refcnt`，增引用 `+1`、减引用 `-1`，**归零立即释放**（实时无 STW 停顿，但**无法解决循环引用**如 `a.ref = b; b.ref = a`）。
2. **标记-清除（Mark-and-Sweep）**：专门扫描可能形成环的**容器对象**（`list`、`dict`、`set`、类实例等），识别不可达孤立环并回收。
3. **分代回收（Generational GC）**：基于弱代假说分为 **0 / 1 / 2 三代**，存活对象逐代晋升，0 代高频扫描、2 代低频扫描。
4. **底层内存优化与弱引用**：
   - **小对象池 `pymalloc`**：`≤ 512B` 对象由专属 Arena / Pool / Block 内存池分配，减少 OS `malloc`/`free` 碎片；
   - **小整数池 & 字符串驻留（Interning）**：启动时预分配 `[-5, 256]` 小整数全局复用；符合标识符规则的短字符串自动驻留复用，省内存且加速比较；
   - **弱引用（`weakref`）**：不增加引用计数（对象销毁自动失效），常用于 `WeakValueDictionary` 缓存防泄漏。

#### 2. 常见内存泄漏与排查工具

- **常见泄漏源**：无限增长的全局 `dict` / 无 `maxsize` 的 `@cache`、未关闭的异步 HTTP Session / 文件 / 数据库连接、长生命周期对象误引用大对象。
- **排查工具**：内存定位用 **`tracemalloc`**（对比快照 `snapshot2.compare_to(snapshot1, "lineno")` 精确定位代码行）、`gc.get_objects()`、`objgraph`；CPU 剖析用 **`cProfile`** 与 **`py-spy`**（低开销线上采样火焰图）。

---

### 4.3 GIL 与并发模型选型

#### 1. 什么是 GIL，为什么存在？

- **GIL（Global Interpreter Lock，全局解释器锁）** 是 CPython 解释器级互斥锁：**同一进程内同一时刻仅允许一个线程执行 Python 字节码**。
- **存在原因**：保护非线程安全的**引用计数**（避免细粒度锁开销并简化 C 扩展生态）。
- **释放时机**：执行阻塞 **IO 系统调用**（网络、磁盘、DB、`time.sleep`）或释放 GIL 的 C 扩展（如 NumPy / PyTorch 计算）时**主动释放 GIL**；纯 Python CPU 计算则按时间片（默认 5ms）竞争切换，无法利用多核。
- **有 GIL 为什么多线程仍需加锁？**：GIL 只保护**单条字节码**及 CPython 内部状态，**不保证用户代码复合操作的原子性**；例如 `count += 1` 会编译为 `LOAD → BINARY_OP → STORE` 多条字节码，线程可能在指令间因时间片耗尽发生切换导致竞态条件与丢更新，因此多线程修改共享变量仍必须用 `threading.Lock`。
- **前沿演进**：**Python 3.13**（PEP 703）引入**实验性无 GIL（Free-Threaded）构建**；**Python 3.14**（PEP 779）正式升级为**官方支持的可选构建**（底层改用**偏向引用计数 + 对象级细粒度锁**，单线程约有 5%~10% 开销，支持多线程 CPU 真并行及多线程跑多事件循环；默认构建仍保留 GIL）。

#### 2. 多进程 vs 多线程 vs `asyncio` 协程

| 维度 | 多进程（`multiprocessing`） | 多线程（`threading`） | 异步协程（`asyncio`） |
| :--- | :--- | :--- | :--- |
| **受 GIL 限制** | 否（独立进程独立 GIL，真多核并行） | CPU 受限；IO 时释放 GIL | 单线程事件循环（无锁竞争） |
| **切换与内存开销** | 大（OS 进程切换，内存隔离，IPC 序列化） | 中（OS 线程切换，每线程数 MB 栈） | **极小**（用户态协作切换，单线程可撑数万并发） |
| **数据共享** | 需 `Queue` / `Pipe` / 共享内存 | 共享内存（需加锁） | 共享内存（仅在 `await` 点切换） |
| **适用场景** | **CPU 密集型** | 少量 **IO 密集型**、需调同步阻塞库 | **高并发 IO 密集型**（HTTP API、数据库/向量库查询、流式通信） |

> **`multiprocessing` 的 `fork` vs `spawn` 陷阱**：Linux 默认 `fork`（写时拷贝，启动快），但父进程已启多线程或已初始化 CUDA / gRPC / 事件循环时极易导致子进程**死锁**；涉及多线程、异步或 GPU 的服务应显式设 `spawn`（`multiprocessing.set_start_method("spawn")`，macOS / Windows 默认即 `spawn`）。

---

### 4.4 `asyncio` 异步编程

#### 1. 核心对象与编排原语

- **`Coroutine` vs `Future` vs `Task`**：
  - `Coroutine`：调用 `async def` 返回的可挂起对象，**不会自行调度**；
  - `Future`：代表异步操作「未来结果」的底层占位对象；
  - `Task`：`Future` 子类，包装 `Coroutine` 并提交给**事件循环（Event Loop，底层基于 OS `epoll`/`kqueue`）**并发调度。
- **核心原语**：
  - `asyncio.create_task(coro)`：调度协程为后台并发任务。
  - `asyncio.gather(*coros, return_exceptions=False)`：并发执行并按输入顺序收集结果。
  - **`asyncio.TaskGroup()`**（✨ **3.11+ 结构化并发**）：任一子任务抛异常时自动取消同组所有未完成子任务，退出 `async with` 聚合抛出 `ExceptionGroup`，杜绝孤儿任务。
  - **`asyncio.as_completed` / `asyncio.wait(..., return_when=FIRST_COMPLETED)`**：按完成顺序消费，或实现多路竞速（先到先得、取消慢路）。
  - **`asyncio.Semaphore(n)`** / **`asyncio.Lock()`**：并发限流与协程锁（**严禁在协程里用 `threading.Lock`**，会死锁事件循环）。
  - **`asyncio.wait_for(coro, timeout)`** / **`asyncio.timeout(sec)`**（✨ **3.11+**）：超时自动取消并抛 `TimeoutError`。
  - **`contextvars.ContextVar`**（3.7+）：**协程级上下文变量**（异步版 `ThreadLocal`）。并发协程共享同一线程，`threading.local()` 会串数据，传递 `trace_id` / 请求上下文必须用 `ContextVar`。

#### 2. 异步高频坑与卡顿排查

1. **在 `async def` 中调同步阻塞代码**（`requests.get`、`time.sleep`、同步 DB 驱动、重 CPU 计算）：**卡死整个事件循环**！
   - 解法：IO 优先换异步库（`httpx.AsyncClient`、`asyncio.sleep`）；同步阻塞 IO 用 **`await asyncio.to_thread(sync_fn, *args)`**（✨ **3.9+**）丢线程池；**重 CPU 计算**（线程池仍受 GIL 限制）用 **`await asyncio.get_running_loop().run_in_executor(ProcessPoolExecutor(), cpu_fn, arg)`** 交进程池。
   - **卡顿排查**：开启 **`PYTHONASYNCIODEBUG=1`**（或 `loop.set_debug(True)`）自动告警耗时超 `100ms` 的慢回调，配合 `py-spy` 定位阻塞帧。
2. **`create_task` 未保存强引用**：事件循环只对任务持弱引用，需放进全局 `set` 并挂 `task.add_done_callback(bg_tasks.discard)` 防任务被提前 GC。
3. **吞掉 `CancelledError`**：Python 3.8+ 中 `CancelledError` 继承自 `BaseException`；捕获做清理后**必须重新 `raise`**，否则破坏上层取消与超时机制。

??? info "展开查看 `asyncio` 并发限流、超时、`TaskGroup` 与异步流式生成器模板"
    ```python
    import asyncio
    from collections.abc import AsyncIterator

    sem = asyncio.Semaphore(5)

    async def fetch_one(url: str) -> str:
        async with sem:
            async with asyncio.timeout(10):                    # 3.11+ 超时控制
                return await asyncio.to_thread(sync_call, url) # 同步阻塞 IO 转线程池

    async def fetch_all(urls: list[str]) -> list[str]:
        tasks: list[asyncio.Task[str]] = []
        async with asyncio.TaskGroup() as tg:                  # 3.11+ 结构化并发
            for u in urls:
                tasks.append(tg.create_task(fetch_one(u)))
        return [t.result() for t in tasks]

    # 异步生成器（用于流式输出 / SSE）
    async def token_stream() -> AsyncIterator[str]:
        for chunk in ["Hello", " ", "World"]:
            await asyncio.sleep(0.05)
            yield f"data: {chunk}\n\n"
    ```

---

## 五、工程生态与异步 Web 实践

### 5.1 模块导入、子进程安全与现代工具链

- **模块导入机制**：`import mod` 按序查找：① `sys.modules` 缓存（同进程只执行一次，天然单例）→ ② 内置模块 → ③ `sys.path`。
- **循环导入 3 种解法**：① 拆公共模块；② 函数内延迟导入；③ 仅类型标注引用放进 `if TYPE_CHECKING:`（3.14 默认延迟注解，低版本配 `from __future__ import annotations`）。
- **脚本入口保护**：`if __name__ == "__main__":` 仅直接运行时执行，被 `import` 时跳过。
- **子进程执行与安全**：
  - 同步 `subprocess.run(["python", script], capture_output=True, text=True, timeout=10, check=True)`；
  - 异步 `await asyncio.create_subprocess_exec("python", script, stdout=PIPE, stderr=PIPE)`；
  - **安全铁律**：参数传**列表**并保持 `shell=False` 防命令注入，务必设置 `timeout`。
- **现代工具链**：`pyproject.toml` + `uv`（环境与锁文件）+ `ruff`（格式化与 Lint）+ `mypy` / `pyright`（静态类型检查）。

---

### 5.2 Pydantic v2 数据校验与序列化

- **定位与性能**：对比只消样板代码的 `@dataclass`，Pydantic v2 将核心校验/序列化引擎用 **Rust（`pydantic-core`）** 重写，性能较 v1 提升 5x~50x，提供运行期强类型校验、自动类型转换与 JSON Schema 生成。
- **v2 核心 API（相对 v1 变更）**：
  - `model.model_dump()` / `model.model_dump_json()`（替代 v1 `.dict()` / `.json()`）
  - `Model.model_validate(data)` / `Model.model_validate_json(s)`（替代 v1 `.parse_obj()` / `.parse_raw()`）
  - `Model.model_json_schema()`（替代 v1 `.schema()`，导出标准 JSON Schema，用于结构化输出与接口契约）
  - `TypeAdapter(list[Item]).validate_python(raw)`：校验非 `BaseModel` 的任意泛型/联合类型。
- **校验器与字段别名**：`@field_validator`（单字段）、`@model_validator(mode="before" | "after" | "wrap")`（跨字段/原始输入预处理）；`Field(alias="userId")` 配 `model_config = ConfigDict(populate_by_name=True)` 兼容驼峰与蛇形命名。

---

### 5.3 FastAPI 与异步部署架构

#### 1. WSGI vs ASGI 与三层架构

| 维度 | WSGI（Flask / 传统 Django） | ASGI（FastAPI / Starlette） |
| :--- | :--- | :--- |
| **执行模型** | 同步阻塞（单请求占一线程或进程） | 原生异步事件循环（等待 IO 时立即切换处理其他请求） |
| **长连接与流式** | 极易打满线程池 | 原生支持 **SSE**、**WebSocket**、高并发长耗时流式响应 |

- **Uvicorn → Starlette → FastAPI 三层分工**：
  - **Uvicorn**：ASGI 服务器，管底层 Socket 与 HTTP/WebSocket 协议解析（常配 `uvloop` + `httptools`）；
  - **Starlette**：轻量 ASGI 框架，提供路由、中间件、WebSocket、`StreamingResponse`、`BackgroundTasks`；
  - **FastAPI**：基于 Starlette，整合 **Pydantic** 与 **Type Hints** 实现自动校验、依赖注入与 OpenAPI 文档。

#### 2. FastAPI 核心机制与生产部署

- **路由线程模型（高频易错点）**：
  - **`async def` 路由**：直接跑在主事件循环——**严禁写任何同步阻塞 IO**；
  - **普通 `def` 路由**：自动丢进内部 AnyIO 线程池执行，不阻塞事件循环。
- **依赖注入 `Depends` 与 `yield` 依赖**：树状递归解析，单请求默认缓存（`use_cache=True`）；`yield` 依赖前半段获取资源，`finally` 后半段在**响应发出后**必定清理；统一异常通过 `@app.exception_handler(...)` 拦截。
- **SSE 流式响应与客户端断开止损**：`StreamingResponse(async_gen(), media_type="text/event-stream")`；在异步生成器内用 `try ... yield ... finally:` 捕获 `asyncio.CancelledError`（或 `await request.is_disconnected()`），客户端断开时立即取消上游请求并释放连接。
- **连接池复用（`lifespan`）**：勿每请求新建 `async with httpx.AsyncClient():`（反复 TCP/TLS 握手且耗尽 FD），应在 FastAPI **`lifespan`** 生命周期中复用全局 `AsyncClient` 连接池，退出时统一关闭。
- **经典生产部署架构**：
  ```text
  Client ──▶ Nginx (反向代理/TLS/SSE 需配 proxy_buffering off;)
                │
                ▼
         Gunicorn Master (多进程管理，绕开 GIL 利用多核)
            ├── Uvicorn Worker 1 (单进程内 uvloop 事件循环，处理高并发异步 IO)
            ├── Uvicorn Worker 2
            └── ...
  ```
  *(也可直接使用 `uvicorn app:app --workers N`。)*

---

## 六、跨语言差异速查表

对比 **Java / C / C++ / Go / JS / Rust**，浓缩最容易凭其他语言直觉写错的差异（作用域、OOP、拷贝原理详见第三章）。

### 6.1 除法（`/` 与 `//`）、取模（`%`）与 `round()`

- **除法**：`/` **永远返回 `float`**（`4 / 2 == 2.0`，无需 `3.0 / 2`）；`//` **向下取整（向 $-\infty$）**，`-3 // 2 == -2`（C / C++ / Java / Go / Rust 整数 `/` 向 `0` 取整为 `-1`；Python 向 `0` 取整写 `int(a / b)`，超大整数 `> 2^53` 注意浮点精度）。
- **取模 `%`**：所有语言满足 **`a % b = a - 整数商 * b`**，差异仅在商的取整方向——C / C++ / Java / Go / JS / Rust 余数与**被除数 `a` 同号**；Python 余数与**除数 `b` 同号**（`b > 0` 落 `[0, b - 1]`，`b < 0` 落 `[b + 1, 0]`）：

| 表达式 | C / C++ / Java / Go / JS / Rust | Python |
| :--- | :---: | :---: |
| `7 % 3` | `1` | `1` |
| `-7 % 3` | **`-1`** | **`2`** |
| `7 % -3` | **`1`** | **`-2`** |
| `-7 % -3` | `-1` | `-1` |

> Java 的 **`((a % MOD) + MOD) % MOD`** 与 **`Math.floorMod(a, MOD)`** 在 `MOD > 0` 和 `MOD < 0` 下均严格等价于 Python 的 `a % MOD`；`if (r < 0) r += MOD` 仅适用于 `MOD > 0`。

- **`round()` 银行家舍入**：向最近偶数舍入（`round(2.5) == 2`、`round(3.5) == 4`，与 Java/C++ 不同）；精确十进制四舍五入用 `decimal.Decimal.quantize`。

---

### 6.2 数值、比较、布尔与运算符差异

| 差异点 | Python 表现 | 对比其他语言 | 正确写法 |
| :--- | :--- | :--- | :--- |
| **无 `++` / `--`** | `i++` 语法错；`++i` 是 `+(+i)`，**不报错也不自增** | C / C++ / Java / Go / JS 支持自增 | `i += 1` |
| **无限精度整数 & `~x`** | `int` 不溢出；`~x == -(x + 1)` 按无限位补码算 | C / C++ / Java / Go / Rust 固定 32/64 位 | 32 位位运算手动 `& 0xFFFFFFFF` |
| **`==` vs `is`** | **`==` 比值，`is` 比内存地址 `id()`**（小整数缓存 `[-5, 256]`） | 与 Java 相反（`==` 比引用、`.equals()` 比值） | 比值一律 `==`；`is` 只用于 `is None` / `is not None` |
| **`bool` 是 `int` 子类** | `True == 1`、`False == 0`，`{1: 'a', True: 'b'}` 只剩 1 键 | Java / Go / Rust 严格隔离 | 勿在同一字典/集合混用 `bool` 与 `0`/`1` |
| **空容器为假（Falsy）** | `[]`、`{}`、`set()`、`""`、`0`、`None` 均为 `False`；但 `[] == False` 为 `False` | JS 中 `[]` / `{}` 为 Truthy | 判空写 `if not arr:`；区分 `0` 与 `None` 写 `if x is None:` |
| **`and` / `or` 返回原值** | 返回决定结果的操作数本身（`0 or 5 == 5`），类似 JS | Java / C++ / Go / Rust 强制返回 `bool` | 需纯布尔套 `bool(...)` |
| **位运算优先级** | `&` `\|` `^` 优先级**高于** `==` `!=` | C / C++ / Java 中 `==` 高于 `&` | 统一加括号 `(x & 1) == 0` |
| **Type Hints 不做运行期校验** | `def f(x: int)` 传字符串运行不报错 | Java / Go / Rust 编译期强校验 | 静态用 `mypy`/`pyright`，运行期用 `Pydantic` |
| **`NaN` 比较** | `float('nan') == float('nan')` 为 `False` | IEEE 754 通用 | 判 NaN 用 `math.isnan(x)` |

---

### 6.3 容器、异常与运行时高频陷阱速查

| 陷阱 | Python 表现 | 对比其他语言 | 规避方式 |
| :--- | :--- | :--- | :--- |
| **读不存在的字典键** | `d[k]` 直接抛 `KeyError` | Java `null`；Go 零值；JS `undefined`；C++ 自动插 `0` | `d.get(k, 0)`、`defaultdict` 或 `Counter` |
| **`heapq` 比较不可比较对象** | `(val, obj)` 在 `val` 相等时继续比 `obj`，未定义 `<` 抛 `TypeError` | Java / C++ 比较器可只比指定字段 | 插入自增序号 `(val, idx, obj)` |
| **默认递归深度仅 1000** | 深递归抛 `RecursionError` | C / C++ / Java / Rust 栈深得多 | `sys.setrecursionlimit(10**6)` 或改迭代 |
| **遍历时增删容器** | `dict`/`set` 增删抛 `RuntimeError`；`list` 删除会跳元素 | Java `Iterator` 抛并发修改异常 | 遍历副本 `list(d)` 或推导式新建 |
| **异常捕获写法** | `except A, B:` 语法错；裸 `except:` 会吞 `KeyboardInterrupt` / `SystemExit` | — | 多异常加括号 `except (A, B):`；兜底写 `except Exception:` |
| **字符串不可原地修改** | `s[0] = 'a'` 抛 `TypeError` | C++ `std::string` 可原地改 | 转 `list(s)` 修改后 `"".join(...)` |
| **无隐式字符串拼接** | `"a" + 1` 抛 `TypeError` | Java / JS 自动转字符串 | `f"a{1}"` 或 `"a" + str(1)` |
| **单元素元组与一次性迭代器** | `(1)` 是整数 `1`；`reversed` / `zip` / `merge` 消费一次即空 | 类似 Java `Stream` | 单元素写 `(1,)`；复用需转 `list(it)` |
