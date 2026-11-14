```cpp
#pragma once

#include <cstddef>
#include <optional>
#include <stdexcept>

template <typename T>
class RingBuffer {
private:
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t count_;
    T* buffer_;

public:
    explicit RingBuffer(std::size_t capacity) 
        : capacity_(capacity), head_(0), tail_(0), count_(0), buffer_(new T[capacity]) {}

    ~RingBuffer() {
        delete[] buffer_;
    }

    bool push(const T& value) {
        if (count_ == capacity_) {
            return false;
        }
        buffer_[head_] = value;
        head_ = (head_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (count_ == 0) {
            return std::nullopt;
        }
        T value = buffer_[tail_];
        tail_ = (tail_ + 1) % capacity_;
        --count_;
        return value;
    }

    std::size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == capacity_;
    }
};
```