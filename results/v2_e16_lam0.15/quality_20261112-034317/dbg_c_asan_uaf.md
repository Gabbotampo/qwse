The AddressSanitizer report indicates a **heap-use-after-free** error in your `list_free` function. Let's break down the issue and then provide the corrected code.

---

### 🔍 **Understanding the Error**

The error message says:

```
==4242==ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000018 ...
```

This means that the program is trying to **access memory** that has already been **freed**.

Looking at the stack trace:

- The error occurs in `list_free` at line 31 (`free(n->payload);`).
- Then, at line 33 (`free(n);`), the node itself is freed.

But the error is happening **after** the node has been freed. That suggests that the loop is using a node that has already been freed.

---

### 🧠 **Root Cause**

The problem is in the loop:

```c
for (struct node *n = head; n != NULL; n = n->next) {
    free(n->payload);
    free(n);
}
```

Here's what happens:

1. `n` starts at `head`.
2. `free(n->payload);` frees the payload.
3. `free(n);` frees the node itself.
4. Then, `n = n->next` is executed, but `n` now points to a freed node.

The next iteration of the loop will use the `next` pointer of a node that has already been freed, leading to a **use-after-free** error.

---

### ✅ **Corrected Code**

To fix this, we need to **free the node first**, then move to the next node. Because `n->next` is still valid until the node is freed.

Here's the corrected version:

```c
void list_free(struct node *head) {
    struct node *current = head;
    while (current != NULL) {
        struct node *next = current->next;  // Save next before freeing
        free(current->payload);
        free(current);
        current = next;
    }
}
```

---

### 📝 **Explanation of the Fix**

- We use a `while` loop instead of a `for` loop for better control.
- We store `current->next` in a temporary variable `next` **before** freeing `current`.
- Then we free `current->payload` and `current`.
- Finally, we move `current` to `next`, which is still valid.

This ensures that we never access a freed node.

---

### 📌 Summary

| Original Code | Problem | Corrected Code |
|--------------|---------|----------------|
| `for (struct node *n = head; n != NULL; n = n->next)` | Uses freed node in `n->next` | `while (current != NULL)` with `next = current->next` |
| `free(n->payload);` | Frees payload | Same |
| `free(n);` | Frees node | Same |
| `n = n->next` | Uses freed node | `current = next` |

This fix ensures that the loop correctly traverses the list without accessing freed memory.