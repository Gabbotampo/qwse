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
    size_t size_;

    void increment(size_t& index) const {
        index = (index + 1) % capacity_;
    }

public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), head_(0), tail_(0), size_(0) {
        buffer_.reset(new std::optional<T>[capacity]);
    }

    bool push(const T& value) {
        if (full()) return false;
        buffer_[head_].emplace(value);
        increment(head_);
        ++size_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) return std::nullopt;
        std::optional<T> value = std::move(buffer_[tail_]);
        buffer_[tail_].reset();
        increment(tail_);
        --size_;
        return value;
    }

    size_t size() const {
        return size_;
    }

    bool full() const {
        return size_ == capacity_;
    }

    bool empty() const {
        return size_ == 0;
    }
};
```