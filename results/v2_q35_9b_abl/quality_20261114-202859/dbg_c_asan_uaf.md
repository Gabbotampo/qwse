### Analysis of the AddressSanitizer Report

The error is a **`heap-use-after-free`**. This means the code tried to read data from a memory address that had already been marked as "free" by the `free()` function.

Looking at the specific details:
1.  **The Location**: The error occurs at `src/list.c:31` inside the loop.
2.  **The Read**: It is reading `n->payload` (size 8 bytes, likely a `char*` or `int*`).
3.  **The Address**: `0x602000000018`.
4.  **The Region**: The report notes this address is **8 bytes inside** a 16-byte region (`[0x...10, 0x...20)`).

**The Root Cause:**
In C, when you `free()` a pointer, the memory isn't immediately wiped; it's just marked as available. However, if you have a linked list where nodes are allocated separately from their payloads, the logic usually looks like this:
1.  Allocate node: `malloc(sizeof(struct node))`
2.  Allocate payload: `malloc(sizeof(int))` and assign it to `node->payload`.

The bug happens because the code frees the **node** (`free(n)`) *before* freeing the **payload** (`free(n->payload)`).

Wait, looking at your provided code:
```c
free(n->payload); // Line 31
free(n);          // Line 33
```
If the code is exactly as you pasted, why is it failing?

**The subtle issue:**
The AddressSanitizer report says the read is at `...0018`, which is 8 bytes into a 16-byte region. This suggests that `n` itself (the node) is 16 bytes (perhaps containing padding or alignment), and `n->payload` is pointing to the start of that same 16-byte block.

Actually, the most common scenario for this specific error pattern in a linked list is that `n` and `n->payload` are pointing to the **same memory block**, or the alignment is causing `n->payload` to point slightly off-center.

However, the classic "Use-After-Free" in a simple list usually implies a logic error where the pointer update happens too early, but here the loop structure is standard.

Let's re-examine the specific ASan output:
`freed by thread T0 here: ... in list_free src/list.c:33`
`READ ... at ... list_free src/list.c:31`

This confirms the sequence: Read Payload -> Free Node.
If `n->payload` is a pointer to a separate block, this works fine.
If `n->payload` is actually pointing to the node itself (e.g., if the payload is the rest of the struct), then freeing `n` invalidates the pointer.

**The most likely scenario:**
You have a `struct node` that is 16 bytes (e.g., `char` + `int` + padding). You allocated the node, and you set `n->payload` to point to `n` itself (or a specific offset), intending to free the whole thing later.

But the simplest explanation for the "8 bytes inside" comment is that `n` (the node) is 16 bytes, and `n->payload` is pointing to the beginning of that 16-byte block. When you `free(n)`, that 16-byte block is marked free. Then, on the next iteration (or the current one if the logic is slightly off), you read `n->payload`.

**Wait, there is a simpler explanation:**
If `n->payload` is a pointer to a separate allocation, the code looks correct. The error implies that `n->payload` is pointing to the **same address** as `n` (or very close to it).

Let's assume the standard fix for a linked list where the payload is separate:
The code provided:
```c
for (struct node *n = head; n != NULL; n = n->next) {
    free(n->payload);
    free(n);
}
```
If `n->payload` is a `char*` (8 bytes on 64-bit systems), and the node is 16 bytes, the alignment is usually fine.

**The Real Culprit: The Pointer Update**
Actually, looking closely at the ASan output again:
`READ of size 8 at 0x602000000018`
`freed by ... free(n)`

If `n` is at `0x...0010` (16 bytes), and `n->payload` is at `0x...0018` (8 bytes inside), then `n->payload` is pointing to the **second half** of the node structure itself.

This happens if you allocated the node, and then did something like `n->payload = n;` (perhaps to handle the last element or a specific data structure).

**The Correction Strategy:**
To fix this, you must ensure that when you free the node, the pointer stored in `n->payload` is either already freed, or you save the `next` pointer before messing with the payload.

However, the most robust fix for a generic list where `payload` is a separate allocation is simply to ensure the order is correct. But if the error persists, it's often because `n` itself is being freed while `n->payload` still points to it.

**Let's look at the "Saved Pointer" pattern:**
The safest way to traverse a list where the node and its payload might overlap or interact is to save the `next` pointer immediately.

But wait, the code does exactly that: `n = n->next`.
If `n` is freed at line 33, `n` must still be valid at line 31.
The issue is likely that `n->payload` is pointing to the **same address** as `n`.

**Scenario:**
1. `struct node` is 16 bytes.
2. `n` points to address `X`.
3. `n->payload` points to address `X + 8` (or `X` itself).
4. `free(n)` frees the 16-byte region.
5. Next iteration, we read `n->payload` (which is now dangling).

**The Fix:**
You need to save the `next` pointer *before* potentially invalidating the current node's state, or ensure the payload is freed correctly.

Here is the corrected loop with the standard "Save Next" optimization, which is the most reliable fix for linked lists to prevent any pointer confusion:

```c
void list_free(struct node *head) {
    // Save the next pointer immediately to avoid relying on n->next 
    // if n->payload or n itself gets modified/freed unexpectedly.
    for (struct node *n = head; n != NULL; n = n->next