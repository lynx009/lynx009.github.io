---
date: 2027-01-01
tags:
  - Python
---

# Python 杂记

记录 Python 日常刷题与开发中高频遇到的语言机制、规范与避坑点。

---

## 1. 万物皆对象

Python 的核心设计哲学是“万物皆对象”——代码中几乎所有元素在底层都是内存里的对象，拥有各自的 `id`、类型和属性：

- **基础数据是对象**：整数、字符串等自带方法与属性（如 `(1).bit_length()`）。
- **`None` 是单例对象**：它是 `NoneType` 类的唯一实例，程序运行期间全局只有一个。
- **函数与模块是对象**：可像普通变量一样传递、存入集合，甚至动态挂属性。
- **类本身也是对象**：`class` 定义的类，本质上是由元类 `type` 创建出来的对象。

---

## 2. 命名规范（PEP 8）

Python 核心使用**下划线分割（`snake_case`）**和**大驼峰（`PascalCase`）**，不推荐小驼峰。

| 适用对象 | 规范 | 示例 |
| :--- | :--- | :--- |
| 变量、函数、方法 | 全小写 + 下划线 | `sub_length`, `merge_list()` |
| 模块（`.py`）、包 | 全小写（尽量短） | `utils.py`, `my_package` |
| 类、自定义异常 | 大驼峰 | `ListNode`, `ValueError` |
| 常量 | 全大写 + 下划线 | `MAX_LENGTH` |
| 私有属性 / 方法 | 单下划线开头 | `_internal_helper()` |

---

## 3. 函数、方法与三种类内方法

### 函数（Function）vs 方法（Method）

- **表面区分**：函数独立定义，直接按名称调用；方法定义在 `class` 内部，通过实例或类调用。
- **底层本质**：核心区别在于**是否绑定（Bound）了对象**。
  - 绑定了实例（`self`）或类（`cls`）的，底层类型为 `method`。
  - 未绑定的均为 `function`。`@staticmethod` 虽然习惯称作“静态方法”，但底层 `type()` 实际上是 `function`。

### 实例方法、`@classmethod`、`@staticmethod` 对比

| 类型 | 自动传入参数 | 底层类型 | 典型使用场景 |
| :--- | :--- | :--- | :--- |
| **实例方法** | `self`（当前实例） | `method` | 读写实例属性或调用其他实例方法 |
| **类方法 `@classmethod`** | `cls`（当前类本身） | `method` | 备用构造函数（工厂方法，如 `from_string()`）或操作类属性 |
| **静态方法 `@staticmethod`** | 无 | `function` | 逻辑与类相关但用不到 `self` 和 `cls`，仅用类做命名空间分组 |

**为什么 `@classmethod` 中用 `cls(...)` 而不是写死类名？**

为了**兼容继承**。类本身也是对象，子类调用继承来的类方法时，Python 会自动把**子类**传给 `cls`，从而正确构造出子类实例而非父类实例。

---

## 4. `==` vs `is` 与 `None` 判空

在 LeetCode 链表题里，用 `slow == fast`、`pA == pB` 或 `cur == None` 之所以能 AC，是因为官方 `ListNode` **没有重写 `__eq__`**：

- Python 中所有自定义类默认继承自 `object`；未实现 `__eq__` 时，`==` 调用 `object.__eq__`，默认比较对象内存地址，效果与 `is` 相同。
- 一旦类重写了 `__eq__`，`cur == None` 会调用 `cur.__eq__(None)`。若未做类型保护，会直接报错：

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    # 踩坑写法：cur == None 时访问 None.val，抛出 AttributeError
    def __eq__(self, other):
        return self.val == other.val

    # 规范写法：先做类型检查
    def __eq__(self, other):
        if not isinstance(other, ListNode):
            return False  # 或 return NotImplemented
        return self.val == other.val
```

**最佳实践（PEP 8）**：判断同一对象或判空一律使用 **`is` / `is not`**（如 `pA is pB`、`cur is None`）：

- 语义明确（身份比较而非值比较）；
- 直接比较内存地址，省去 `__eq__` 查找与调用开销；
- 完全绕过 `__eq__`，无论类内部如何重写都绝对安全。

---

## 5. 类型注解（Type Hints）的约束边界

Python 运行时中，类型注解只是**声明/元数据**，解释器**不做任何强制检查**。

例如函数签名写了 `-> ListNode | None`，运行时实际 `return` 了一个 `int`，并不会在返回处报错，而是会继续执行到访问 `.val` 时才抛出 `AttributeError`。

要让类型注解真正起到检查作用，需依赖外部工具：

- **静态检查（运行前）**：IDE 内置检查（VS Code Pylance、PyCharm）或命令行工具（`mypy`、`pyright`）。在线判题环境（如 LeetCode）通常直接运行代码，不会执行静态检查。
- **运行时校验（第三方库）**：如 `Pydantic`（常见于 FastAPI 接口校验）或 `typeguard`，主动读取注解并在运行时拦截非法类型。

---

## 6. `range()` 的步长限制

- `range(start, stop, step)` 的 `step` 必须是**固定整数**，循环开始前即已确定，不支持迭代过程中动态改变（如指数步长 `1 << i`）。
- 需要动态步长时，改用 `while` 循环手动更新步长变量（如 `step <<= 1`）。
