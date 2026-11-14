```cpp
#include <cstddef>
#include <optional>
#include <stdexcept>

template <typename T>
class RingBuffer {
private:
    std::size_t capacity_;
    std::size_t read_idx_;
    std::size_t write_idx_;
    std::size_t count_;
    T* buffer_;

public:
    explicit RingBuffer(std::size_t capacity) 
        : capacity_(capacity), 
          read_idx_(0), 
          write_idx_(0), 
          count_(0), 
          buffer_(new T[capacity]) {}

    ~RingBuffer() {
        delete[] buffer_;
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

    std::size_t size() const {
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