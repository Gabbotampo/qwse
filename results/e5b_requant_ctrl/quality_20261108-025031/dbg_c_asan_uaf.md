The **AddressSanitizer** report indicates a **heap-use-after-free** error in your `list_free` function. Let's break down what's happening and then provide the corrected version.

---

### 🔍 **Understanding the Error**

The error message says:

```
ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000018
```

This means that your program **freed memory** at that address, and then **accessed it again** after it was freed — which is undefined behavior.

The relevant lines from the report:

- The error occurs in `list_free` at line 31 (probably `free(n->payload);`)
- The memory was freed in `list_free` at line 33 (`free(n);`)

So, the issue is that you're **freeing the node's payload**, then **freeing the node itself**, and then **using the node again** in the loop.

---

### 🧠 **What's the Problem?**

In your loop:

```c
for (struct node *n = head; n != NULL; n = n->next) {
    free(n->payload);
    free(n);
}
```

You're doing:

1. `free(n->payload);` → frees the payload
2. `free(n);` → frees the node itself
3. Then, `n = n->next;` → uses the `n` pointer again

But after `free(n);`, the pointer `n` is now pointing to freed memory. So when you do `n = n->next;`, you're using the pointer `n` after it has been freed.

This is a **use-after-free** error.

---

### ✅ **Corrected Code**

To fix this, you need to **free the node first**, then **move to the next node** before using it again.

Here's the corrected version:

```c
void list_free(struct node *head) {
    struct node *n;
    while (head != NULL) {
        n = head;
        free(n->payload);
        free(n);
        head = n->next;
    }
}
```

---

### 📌 **Why This Works**

- We use a `while` loop instead of a `for` loop.
- We store the current node in `n` before freeing it.
- We free the payload and the node.
- Then we move to the next node (`head = n->next`) before the next iteration.

This ensures that we **do not access the node after it has been freed**.

---

### ✅ Summary

- **Error**: Use-after-free due to accessing the node after it was freed.
- **Fix**: Free the node first, then move to the next node.
- **Corrected Loop**: Use a `while` loop and store the current node before freeing it.

Let me know if you'd like a version using a `for` loop as well!