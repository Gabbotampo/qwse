```cpp
#pragma once

#include <cstddef>
#include <optional>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), buffer_(capacity), head_(0), tail_(0), count_(0) {}

    bool push(const T& value) {
        if (full()) return false;
        buffer_[head_] = value;
        head_ = (head_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) return std::nullopt;
        T value = buffer_[tail_];
        tail_ = (tail_ + 1) % capacity_;
        --count_;
        return value;
    }

    size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == capacity_;
    }

    bool empty() const {
        return count_ == 0;
    }

private:
    size_t capacity_;
    std::array<T, capacity_> buffer_;
    size_t head_;
    size_t tail_;
    size_t count_;
};
```