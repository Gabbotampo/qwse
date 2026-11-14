```cpp
#include <optional>
#include <cstddef>

template <typename T>
class RingBuffer {
private:
    std::optional<T> buffer_;
    size_t capacity_;
    size_t head_;
    size_t tail_;
    size_t count_;

    void increment(size_t& index) const {
        index = (index + 1) % capacity_;
    }

public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), head_(0), tail_(0), count_(0) {
        buffer_.reserve(capacity_);
    }

    bool push(const T& value) {
        if (full()) return false;
        buffer_.emplace(head_, value);
        increment(head_);
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) return std::nullopt;
        std::optional<T> result = buffer_.at(tail_);
        increment(tail_);
        --count_;
        return result;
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
};
```