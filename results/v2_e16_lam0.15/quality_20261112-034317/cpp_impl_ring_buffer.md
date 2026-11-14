```cpp
#ifndef RINGBUFFER_H
#define RINGBUFFER_H

#include <cstddef>
#include <optional>
#include <stdexcept>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), buffer_(capacity), read_idx_(0), write_idx_(0), count_(0) {
        if (capacity == 0) {
            throw std::invalid_argument("Capacity must be positive.");
        }
    }

    bool push(const T& value) {
        if (full()) {
            return false;
        }
        buffer_[write_idx_] = value;
        write_idx_ = (write_idx_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) {
            return std::nullopt;
        }
        T value = buffer_[read_idx_];
        read_idx_ = (read_idx_ + 1) % capacity_;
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
    const size_t capacity_;
    std::vector<T> buffer_;
    size_t read_idx_;
    size_t write_idx_;
    size_t count_;
};

#endif // RINGBUFFER_H
```