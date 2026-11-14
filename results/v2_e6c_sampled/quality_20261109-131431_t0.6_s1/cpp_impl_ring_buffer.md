```cpp
#include <cstddef>
#include <optional>

template <typename T>
class RingBuffer {
private:
    std::size_t capacity_;
    std::size_t read_index_;
    std::size_t write_index_;
    std::size_t count_;
    T* buffer_;

public:
    explicit RingBuffer(size_t capacity) : capacity_(capacity), read_index_(0), write_index_(0), count_(0), buffer_(new T[capacity]) {}

    ~RingBuffer() {
        delete[] buffer_;
    }

    bool push(const T& value) {
        if (count_ == capacity_) {
            return false;
        }
        buffer_[write_index_] = value;
        write_index_ = (write_index_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (count_ == 0) {
            return std::nullopt;
        }
        T value = buffer_[read_index_];
        read_index_ = (read_index_ + 1) % capacity_;
        --count_;
        return value;
    }

    size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == capacity_;
    }
};
```