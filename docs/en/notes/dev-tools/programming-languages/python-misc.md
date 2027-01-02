---
date:
  created: 2027-01-01
  updated: 2027-01-02
tags:
  - Python
---

# Python Notes & Gotchas

Concise notes on Python language mechanics, conventions, and common pitfalls encountered in problem solving and day-to-day development.

---

## 1. Everything Is an Object

Python's core philosophy is "everything is an object"—nearly every construct in code exists at runtime as an object in memory with its own `id`, type, and attributes:

- **Primitive values are objects**: Integers, strings, etc. carry their own methods and attributes (e.g. `(1).bit_length()`).
- **`None` is a singleton object**: It is the sole instance of `NoneType` across the entire runtime.
- **Functions and modules are objects**: They can be passed around like regular variables, stored in collections, and even assigned attributes dynamically.
- **Classes themselves are objects**: A `class` definition produces an object instantiated by the metaclass `type`.

---

## 2. Naming Conventions (PEP 8)

Python primarily uses **`snake_case`** and **`PascalCase`**; `camelCase` is discouraged.

| Target | Convention | Examples |
| :--- | :--- | :--- |
| Variables, functions, methods | lowercase with underscores | `sub_length`, `merge_list()` |
| Modules (`.py`), packages | short lowercase | `utils.py`, `my_package` |
| Classes, custom exceptions | PascalCase | `ListNode`, `ValueError` |
| Constants | UPPERCASE with underscores | `MAX_LENGTH` |
| Internal / private attributes & methods | leading single underscore | `_internal_helper()` |

---

## 3. Functions, Methods, and Class-Body Methods

### Function vs. Method

- **Surface distinction**: A function stands alone and is called by name; a method is defined inside a `class` and called via an instance or class.
- **Underlying essence**: The core difference is **whether it is bound to an object**.
  - Bound to an instance (`self`) or a class (`cls`) → underlying type is `method`.
  - Unbound → underlying type is `function`. Even though `@staticmethod` is called a "static method" in OOP terms, its `type()` is actually `function`.

### Instance Method vs. `@classmethod` vs. `@staticmethod`

| Kind | Auto-passed Arg | Underlying Type | Typical Use Case |
| :--- | :--- | :--- | :--- |
| **Instance method** | `self` (current instance) | `method` | Read/write instance state or call other instance methods |
| **Class method (`@classmethod`)** | `cls` (current class) | `method` | Alternative constructors / factories (e.g. `from_string()`), or managing class attributes |
| **Static method (`@staticmethod`)** | None | `function` | Logically grouped under the class namespace without needing `self` or `cls` |

**Why use `cls(...)` instead of hardcoding the class name inside `@classmethod`?**

For **inheritance compatibility**. Because classes are objects in Python, calling an inherited class method on a subclass automatically passes the **subclass** as `cls`, instantiating the subclass rather than the base class.

---

## 4. `==` vs. `is` and Checking for `None`

In LeetCode linked-list problems, `slow == fast`, `pA == pB`, and `cur == None` pass because LeetCode's `ListNode` **does not override `__eq__`**:

- All custom classes inherit from `object`; without a custom `__eq__`, `==` falls back to `object.__eq__`, which compares memory identity just like `is`.
- Once a class overrides `__eq__`, `cur == None` invokes `cur.__eq__(None)`. Without a type guard, it crashes:

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    # Pitfall: cur == None accesses None.val and raises AttributeError
    def __eq__(self, other):
        return self.val == other.val

    # Safe: check type first
    def __eq__(self, other):
        if not isinstance(other, ListNode):
            return False  # or return NotImplemented
        return self.val == other.val
```

**Best practice (PEP 8)**: Always use **`is` / `is not`** for identity checks and `None` checks (e.g. `pA is pB`, `cur is None`):

- Clearer intent (identity comparison vs. value equality);
- Compares memory addresses directly without looking up or calling `__eq__`;
- Completely bypasses `__eq__`, remaining safe regardless of how a class overrides equality.

---

## 5. Type Hints Are Not Enforced at Runtime

At runtime, Python type hints are purely **declarations / metadata**—the interpreter performs **no runtime type checking**.

For example, if a function annotated `-> ListNode | None` returns an `int`, Python will not fail on the `return` statement; it keeps running until accessing `.val` raises `AttributeError`.

Enforcing type hints requires external tools:

- **Static type checking (before runtime)**: IDE checkers (VS Code Pylance, PyCharm) or CLI tools (`mypy`, `pyright`). Online judges like LeetCode typically run code directly without static checking.
- **Runtime validation (third-party libraries)**: Libraries like `Pydantic` (widely used in FastAPI) or `typeguard` inspect annotations and validate types at runtime.

---

## 6. Step Limitation of `range()`

- The `step` argument in `range(start, stop, step)` must be a **fixed integer** determined before iteration starts; it cannot change dynamically during the loop (e.g. exponential growth `1 << i`).
- When a dynamic step is needed, use a `while` loop and update the step manually (e.g. `step <<= 1`).

---

## 7. Nested Functions and Scope (LEGB)

- **Nested function vs. closure**: A function defined inside another function is a **nested function**; it becomes a **closure** when the inner function captures enclosing variables and is returned outside.
- **LEGB and compile-time static binding**: Name resolution follows `Local → Enclosing → Global → Built-in`. Python scans the entire function body at **compile time**: any assignment (`=`, `+=`) to a name anywhere in the function locks that name as a local variable—regardless of mutability—and stops enclosing lookups.
- **Why outer variables cannot be reassigned by default**: Python has no declaration keywords like `let` or `int`; assignment (`=`) itself declares a local variable, which also prevents accidental clobbering of outer state.
- **`nonlocal` / `global` rules (mutating in place vs. rebinding)**:
  - **Read-only / in-place mutation of mutable objects** (e.g. `res.append(3)`, `res[0] = 9`): does not assign to the variable name itself; Python locates the outer object via LEGB and mutates it directly—**no declaration needed**.
  - **Direct assignment** (e.g. `x = 1`, `res = [3, 4]`): creates a new local variable regardless of mutability—**no error, but never updates the outer variable**.
  - **Read-then-assign** (e.g. `x += 1`, `res += [3]`): raises `UnboundLocalError`.
  - **Rebinding an enclosing / global variable** (e.g. pointing outer `res` to a new list): requires `nonlocal` (enclosing function) or `global` (module scope); the two are not interchangeable.

---

## 8. `self`, Classes, and Attribute Lookup

- **What `self` and `cls` really are**: Not keywords—just conventional names for the first parameter (syntactically renameable, but never do so in practice).
- **`self` inside nested functions**: Reuses the enclosing method's `self` directly without adding a `self` parameter. If the enclosing scope has no `self` (e.g. `@staticmethod` or a parameterless function), accessing `self.x` raises `NameError`. Writing `self.x = 1` mutates an attribute rather than rebinding `self`, so it **never needs `nonlocal`**.
- **Parameterless functions in a class**: Omitting `self` / `cls` and `@staticmethod` is valid syntax, but can only be called as `ClassName.func()`; calling on an instance raises `TypeError` (prefer `@staticmethod`).
- **Class attributes vs. instance attributes**: Attributes defined directly in the class body are **class attributes** (shared); attributes bound via `self.x` (inside methods) or `obj.x` (outside) are **instance attributes** (per-instance; `self.x` cannot be written directly in the class body).
- **Attribute lookup chain**: `self` itself resolves via LEGB, while `self.xxx` follows the attribute lookup chain: **instance (`self.__dict__`) → class → base classes (MRO order)**. Assigning `obj.xxx = ...` writes only to the instance and does not modify the class attribute.

---

## 9. Special Names (`__xxx__`)

- **Essence**: Independent of whether it is an attribute or a method—dunder names are Python's reserved namespace for language internals to avoid collisions and mark built-in protocols (do not invent custom dunder names).
- **Categories & usage**:
  - **Special attributes** (e.g. `__dict__`, `__name__`): read directly.
  - **Special methods** (e.g. `__init__`, `__len__`): callable directly in syntax, but aside from `super().__init__()`, should be invoked implicitly via built-in functions or operators.
