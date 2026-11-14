```cpp
#ifndef RING_BUFFER_H
#define RING_BUFFER_H

#include <cstddef>
#include <optional>
#include <vector>

namespace ringbuffer {

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : buffer_(capacity), head_(0), tail_(0), count_(0) {}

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
        return capacity_ == count_;
    }

    bool empty() const {
        return 0 == count_;
    }

private:
    const size_t capacity_;
    std::vector<T> buffer_;
    size_t head_;
    size_t tail_;
    size_t count_;
};

} // namespace ringbuffer

#endif // RING_BUFFER_H
```