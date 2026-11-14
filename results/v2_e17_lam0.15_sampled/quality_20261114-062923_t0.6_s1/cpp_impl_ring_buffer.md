```cpp
#ifndef RING_BUFFER_H
#define RING_BUFFER_H

#include <cstddef>
#include <optional>
#include <vector>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : buffer_(capacity), head_(0), tail_(0), count_(0) {}

    bool push(const T& value) {
        if (count_ == buffer_.size()) {
            return false;
        }
        buffer_[head_] = value;
        head_ = (head_ + 1) % buffer_.size();
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (count_ == 0) {
            return std::nullopt;
        }
        T value = buffer_[tail_];
        tail_ = (tail_ + 1) % buffer_.size();
        --count_;
        return value;
    }

    size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == buffer_.size();
    }

private:
    std::vector<T> buffer_;
    size_t head_;
    size_t tail_;
    size_t count_;
};

#endif // RING_BUFFER_H
```