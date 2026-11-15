```cpp
#include <cstddef>
#include <optional>
#include <type_traits>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity)
        : buffer_(capacity), count_(0) {
        if (capacity > 0) {
            index_.head = 0;
            index_.tail = 0;
        }
    }

    bool push(const T& value) {
        if (full()) {
            return false;
        }
        buffer_[index_.head] = value;
        index_.head = (index_.head + 1) % capacity;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) {
            return std::nullopt;
        }
        T value = buffer_[index_.tail];
        index_.tail = (index_.tail + 1) % capacity;
        --count_;
        return value;
    }

    size_t size() const {
        return count_;
    }

    bool full() const {
        return count_ == capacity;
    }

private:
    struct Index {
        size_t head;
        size_t tail;
    };

    T buffer_;
    Index index_;
    size_t count_;

    size_t capacity() const {
        return count_ == 0 ? index_.tail - index_.head : capacity;
        // Simplified logic: if we use a separate count_, capacity is just the template arg or a stored value.
        // Let's refine the implementation to handle the count correctly.
    }

    bool empty() const {
        return count_ == 0;
    }
};

// Re-implementing cleanly to handle the capacity logic correctly without complex ternaries
template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity)
        : buffer_(capacity), count_(0), capacity_(capacity) {
        if (capacity > 0) {
            index_.head = 0;
            index_.tail = 0;
        }
    }

    bool push(const T& value) {
        if (full()) {
            return false;
        }
        buffer_[index_.head] = value;
        index_.head = (index_.head + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) {
            return std::nullopt;
        }
        T value = buffer_[index_.tail];
        index_.tail = (index_.tail + 1) % capacity_;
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
    struct Index {
        size_t head;
        size_t tail;
    };

    T buffer_;
    Index index_;
    size_t count_;
    size_t capacity_;

    bool empty() const {
        return count_ == 0;
    }
};
```