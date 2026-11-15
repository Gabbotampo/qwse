```cpp
#ifndef RING_BUFFER_HPP
#define RING_BUFFER_HPP

#include <cstddef>
#include <optional>
#include <type_traits>
#include <utility>

template <typename T>
class RingBuffer {
public:
    explicit RingBuffer(size_t capacity)
        : capacity_(capacity)
        , count_(0)
        , head_(0)
        , tail_(0)
    {
        if (capacity_ == 0) {
            buffer_ = nullptr;
        } else {
            buffer_ = new T[capacity_];
        }
    }

    ~RingBuffer() {
        delete[] buffer_;
    }

    // Prevent copying if capacity is dynamic, but allow move semantics
    // Note: Since we use delete[] for dynamic size, copy requires careful handling.
    // For simplicity in a generic template, we allow copy but it copies pointers
    // if dynamic, or just copies the array if static. However, to keep it robust:
    RingBuffer(const RingBuffer& other)
        : capacity_(other.capacity_)
        , count_(other.count_)
        , head_(other.head_)
        , tail_(other.tail_)
    {
        if (capacity_ == 0) {
            buffer_ = nullptr;
        } else {
            buffer_ = new T[capacity_];
            for (size_t i = 0; i < capacity_; ++i) {
                buffer_[i] = other.buffer_[i];
            }
        }
    }

    RingBuffer& operator=(const RingBuffer& other) {
        if (this != &other) {
            delete[] buffer_;
            capacity_ = other.capacity_;
            count_ = other.count_;
            head_ = other.head_;
            tail_ = other.tail_;

            if (capacity_ == 0) {
                buffer_ = nullptr;
            } else {
                buffer_ = new T[capacity_];
                for (size_t i = 0; i < capacity_; ++i) {
                    buffer_[i] = other.buffer_[i];
                }
            }
        }
        return *this;
    }

    RingBuffer(RingBuffer&& other) noexcept
        : buffer_(other.buffer_)
        , capacity_(other.capacity_)
        , count_(other.count_)
        , head_(other.head_)
        , tail_(other.tail_)
    {
        other.buffer_ = nullptr;
        other.count_ = 0;
        other.head_ = 0;
        other.tail_ = 0;
    }

    RingBuffer& operator=(RingBuffer&& other) noexcept {
        if (this != &other) {
            delete[] buffer_;
            buffer_ = other.buffer_;
            capacity_ = other.capacity_;
            count_ = other.count_;
            head_ = other.head_;
            tail_ = other.tail_;

            other.buffer_ = nullptr;
            other.count_ = 0;
            other.head_ = 0;
            other.tail_ = 0;
        }
        return *this;
    }

    bool push(const T& value) {
        if (full()) {
            return false;
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++count_;
        return true;
    }

    bool push(T&& value) {
        if (full()) {
            return false;
        }
        buffer_[tail_] = std::move(value);
        tail_ = (tail_ + 1) % capacity_;
        ++count_;
        return true;
    }

    std::optional<T> pop() {
        if (empty()) {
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

    bool empty() const {
        return count_ == 0;
    }

private:
    T* buffer_ = nullptr;
    size_t capacity_ = 0;
    size_t count_ = 0;
    size_t head_ = 0;
    size_t tail_ = 0;
};

#endif
```