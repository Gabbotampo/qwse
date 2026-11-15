```cpp
#include <cstddef>
#include <optional>
#include <vector>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity)
        : capacity_(capacity),
          buffer_(capacity),
          head_(0),
          tail_(0),
          count_(0) {}

    bool push(const T& value) {
        if (count_ == capacity_) {
            return false;
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (count_ == 0) {
            return std::nullopt;
        }
        T value = std::move(buffer_[head_]);
        head_ = (head_ + 1) % capacity_;
        --count_;
        return value;
    }

    size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == capacity_;
    }

private:
    size_t capacity_;
    std::vector<T> buffer_;
    size_t head_;
    size_t tail_;
    size_t count_;
};
```