### Explanation of the AddressSanitizer Report

The error is a **heap-use-after-free**. Here is the step-by-step breakdown:

1.  **The Error**: `heap-use-after-free on address 0x602000000018`
    *   The program tried to **read** 8 bytes from a memory address that had already been freed.
    *   The address `0x602000000018` is located **8 bytes inside** a 16-byte heap block.
    *   In a typical `struct node`, if the struct is 16 bytes, the first 8 bytes might be the `next` pointer, and the next 8 bytes might be the `payload` pointer (or vice versa, depending on alignment). The key is that the memory was freed, but we are still trying to access it.

2.  **The Location**: `src/list.c:31` and `src/list.c:33`
    *   Line 31 is the loop condition/update: `n = n->next`.
    *   Line 33 is the `free(n)` call.

3.  **The Cause**:
    Let's trace the loop:
    ```c
    for (struct node *n = head; n != NULL; n = n->next) {
        free(n->payload); // Frees the payload, but n is still valid.
        free(n);          // Frees the node itself. Now n is invalid.
    }
    ```
    *   In the last iteration, `n` points to the last node.
    *   `free(n->payload)` frees the payload.
    *   `free(n)` frees the node structure. **The memory for `n` is now returned to the heap.**
    *   The loop update expression `n = n->next` is evaluated **after** the body executes.
    *   However, `n->next` is a field **inside** the node `n`. Since `n` has just been freed, accessing `n->next` is accessing **freed memory**.
    *   If the allocator hasn't overwritten that specific 8-byte slot yet, it might still hold a valid pointer, but technically it's a use-after-free. AddressSanitizer detects this because it can see that the memory was recently freed.

    **Wait, let's look closer at the order.**
    The standard `for` loop:
    ```c
    for (init; condition; update) {
        body;
    }
    ```
    is equivalent to:
    ```c
    init;
    while (condition) {
        body;
        update;
    }
    ```

    So the sequence is:
    1.  `n` points to a node.
    2.  `free(n->payload)`
    3.  `free(n)` → **Node memory is freed.**
    4.  `n = n->next` → **Accesses `n->next` from the now-freed memory.**

    This is the classic bug: **You free the node, then you read its `next` pointer.**

### The Corrected Loop

To fix this, you must save the `next` pointer **before** freeing the node.

#### Option 1: Save `next` before `free(n)`
```c
void list_free(struct node *head) {
    struct node *n = head;
    while (n != NULL) {
        struct node *next = n->next; // Save next pointer
        free(n->payload);
        free(n);                     // Free the node
        n = next;                    // Use the saved pointer
    }
}
```

#### Option 2: Use a temporary pointer in the loop update
You can also do it in a more compact way by using a temporary variable in the update expression, but the `while` loop above is the clearest.

Alternatively, you can free the payload and then update `n` before freeing `n`:

```c
void list_free(struct node *head) {
    for (struct node *n = head; n != NULL; ) {
        struct node *next = n->next; // Save next
        free(n->payload);
        free(n);                     // Free node
        n = next;                    // Advance to next
    }
}
```

### Why this fixes it
By saving `n->next` into a local variable `next` **before** calling `free(n)`, we ensure that the pointer value is copied into the stack (or register) and is no longer dependent on the memory of the node being freed. When we later assign `n = next`, we are using a valid pointer value, not reading from freed memory.