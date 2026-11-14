```cpp
#pragma once

#include <cstddef>
#include <optional>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), buffer_(capacity_), read_idx_(0), write_idx_(0), count_(0) {}

    bool push(const T& item) {
        if (count_ == capacity_) {
            return false;
        }
        buffer_[write_idx_] = item;
        write_idx_ = (write_idx_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (count_ == 0) {
            return std::nullopt;
        }
        T item = buffer_[read_idx_];
        read_idx_ = (read_idx_ + 1) % capacity_;
        --count_;
        return item;
    }

    size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == capacity_;
    }

private:
    const size_t capacity_;
    std::vector<T> buffer_;
    size_t read_idx_;
    size_t write_idx_;
    size_t count_;
};
```