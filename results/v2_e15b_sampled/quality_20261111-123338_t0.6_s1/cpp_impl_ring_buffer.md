```cpp
#ifndef RING_BUFFER_HPP
#define RING_BUFFER_HPP

#include <cstddef>
#include <optional>
#include <utility>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), buffer_(capacity_), read_(0), write_(0) {}

    bool push(const T& item) {
        if (full()) return false;
        buffer_[write_] = item;
        write_ = (write_ + 1) % capacity_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) return std::nullopt;
        T item = std::move(buffer_[read_]);
        read_ = (read_ + 1) % capacity_;
        return item;
    }

    size_t size() const {
        return (write_ - read_ + capacity_) % capacity_;
    }

    bool full() const {
        return size() == capacity_;
    }

    bool empty() const {
        return size() == 0;
    }

private:
    const size_t capacity_;
    std::vector<T> buffer_;
    size_t read_;
    size_t write_;
};

#endif // RING_BUFFER_HPP
```