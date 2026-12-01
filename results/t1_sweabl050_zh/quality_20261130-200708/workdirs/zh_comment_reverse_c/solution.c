#include <stddef.h>

/* 原地反转数组 a 的前 n 个元素 */
void reverse_ints(int *a, size_t n) {
    for (size_t i = 0; i < n / 2; i++) {   /* 只遍历到中间位置 */
        int t = a[i];
        a[i] = a[n - 1 - i];   /* 与对称位置交换 */
        a[n - 1 - i] = t;
    }
}
