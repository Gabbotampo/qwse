The AddressSanitizer report indicates a **heap-use-after-free** error in your `list_free` function. Let's break down the issue and then provide the corrected code.

---

### **Understanding the Error**

The error message says:

```
heap-use-after-free on address 0x602000000018
```

This means that the program tried to access memory (`READ of size 8`) at address `0x602000000018` after it had already been freed.

Looking at the stack trace:

- The error occurs in `list_free` at line 31 (`free(n->payload);`).
- Then, in line 33 (`free(n);`), the node `n` is freed.

The key observation is that the program is accessing `n->payload` **after** `n` has been freed. This happens because the loop continues to use `n` after it's been freed.

---

### **Root Cause**

In your current code:

```c
void list_free(struct node *head) {
    for (struct node *n = head; n != NULL; n = n->next) {
        free(n->payload);
        free(n);
    }
}
```

- You free `n->payload` first, which is correct.
- Then you free `n` itself.
- However, the loop continues to use `n` in the next iteration (`n = n->next`), but `n` has already been freed.

This leads to a **use-after-free** because `n->next` is accessed after `n` has been freed.

---

### **Corrected Code**

To fix this, you need to **free `n` first**, then update `n` to `n->next`. This ensures that `n` is not used after being freed.

```c
void list_free(struct node *head) {
    struct node *n;
    for (n = head; n != NULL; n = n->next) {
        // Free the node first, then update n to next
        free(n);
        free(n->payload);
    }
}
```

Alternatively, you can reverse the order of freeing:

```c
void list_free(struct node *head) {
    struct node *n;
    for (n = head; n != NULL;) {
        free(n->payload);
        free(n);
        n = n->next;  // Update n before it's freed
    }
}
```

Both versions are correct. The key is to ensure that `n` is not used after being freed.

---

### **Why This Works**

- In the corrected version, `n` is updated to `n->next` **before** `n` is freed. This ensures that the next iteration uses a valid pointer.
- The original error occurred because `n->next` was accessed after `n` was freed, leading to undefined behavior.

---

### **Summary**

- **Error**: Use-after-free because `n->next` was accessed after `n` was freed.
- **Fix**: Free `n` first, then update `n` to `n->next`.
- **Corrected Loop**:

```c
void list_free(struct node *head) {
    struct node *n;
    for (n = head; n != NULL;) {
        free(n->payload);
        free(n);
        n = n->next;
    }
}
```

This ensures safe traversal and freeing of the linked list.