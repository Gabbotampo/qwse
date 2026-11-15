```cpp
#include <cstddef>
#include <optional>
#include <type_traits>
#include <limits>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity)
        : capacity_(capacity)
        , size_(0)
        , head_(0)
        , tail_(0)
    {
        if (capacity_ == 0) {
            buffer_.resize(1); // Avoid 0-size issues with modulo
        } else {
            buffer_.resize(capacity_);
        }
    }

    bool push(const T& value) {
        if (full()) {
            return false;
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) {
            return std::nullopt;
        }
        T value = std::move(buffer_[head_]);
        head_ = (head_ + 1) % capacity_;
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

private:
    std::vector<T> buffer_;
    size_t capacity_;
    size_t size_;
    size_t head_;
    size_t tail_;
};
```