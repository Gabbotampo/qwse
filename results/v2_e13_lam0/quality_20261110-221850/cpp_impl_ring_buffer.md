```cpp
#pragma once

#include <cstddef>
#include <optional>
#include <vector>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : buffer_(capacity), read_idx_(0), write_idx_(0), size_(0) {}

    bool push(const T& item) {
        if (full()) return false;
        buffer_[write_idx_] = item;
        write_idx_ = (write_idx_ + 1) % buffer_.size();
        ++size_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) return std::nullopt;
        T item = buffer_[read_idx_];
        read_idx_ = (read_idx_ + 1) % buffer_.size();
        --size_;
        return item;
    }

    size_t size() const {
        return size_;
    }

    bool full() const {
        return size_ == buffer_.size();
    }

    bool empty() const {
        return size_ == 0;
    }

private:
    std::vector<T> buffer_;
    size_t read_idx_;
    size_t write_idx_;
    size_t size_;
};
```