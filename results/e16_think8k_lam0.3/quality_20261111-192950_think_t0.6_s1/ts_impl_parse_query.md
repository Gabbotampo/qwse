<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the function should ignore an optional leading '?'. So I'll start by checking if the string starts with '?'. If it does, I'll slice it off. Otherwise, I'll use the string as is.

Next, the query string is split into pairs by '&'. But I have to skip any empty pairs. So I'll split the string on '&' and filter out any empty strings from the resulting array.

For each pair, I need to split it into key and value using the first '='. So for a pair like 'key=value', splitting on '=' gives me ['key', 'value']. But if there's no '=', like 'key', then the value is empty string. So I'll split each pair into parts, and if there's only one part, the key is that part and value is empty. Otherwise, key is the first part, value is the rest joined by '='.

Wait, no. Because after splitting on '=', if there are multiple '=' in the value, like 'key=val=ue', then splitting on the first '=' would give key as 'key' and value as 'val=ue'. So I should split each pair into two parts using split('=', 2), which splits into at most two parts. That way, even if there are more '=', the value will include the rest.

So for each pair, split into [keyPart, valuePart] using split('=', 2). If there's only one part, valuePart is undefined, so set value to empty string. Otherwise, use the two parts.

Then, decode the key and value. Replace '+' with space first, then decodeURIComponent. Wait, the problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the steps are: replace '+' with ' ' in the key and value, then decodeURIComponent.

So for each key and value part, process them by replacing '+' with space, then decodeURIComponent.

Now, handling duplicate keys. If the same key appears multiple times, it should map to an array of values in order. So I'll need to accumulate the values. So I can initialize an object, and for each key, if it's already present, push the new value into the array. Otherwise, set it as a single-element array.

Putting it all together:

Function steps:

1. Remove leading '?' if present.
2. Split the string into pairs by '&' and filter out empty strings.
3. Initialize an empty object (result: Record<string, string | string[]>).
4. For each pair in the pairs array:
   a. Split into key and value parts using split('=', 2).
   b. Process key: replace '+' with ' ', then decodeURIComponent.
   c. Process value: same as key, but if valuePart is undefined, set to empty string.
   d. Add to result:
      - If key exists, push the processed value into the array.
      - Else, set the key to a new array containing the processed value.
5. Return the result.

Edge cases to consider:

- Empty query string: returns empty object.
- Pair with no '=': key is the whole pair, value is empty.
- Multiple '+' in key or value: replaced with spaces before decoding.
- Decoding errors? Well, decodeURIComponent can throw, but the problem doesn't mention handling errors, so assume input is valid.

Testing examples:

Example 1: qs = "a=b&c=d" → { a: "b", c: "d" }
Example 2: qs = "a=+b&c=d+" → after replacing '+' with space: "a= b", "c= d ", then decode → { a: " b", c: " d " }
Example 3: qs = "a=a&a=b" → { a: ["a", "b"] }
Example 4: qs = "?a=b" → same as "a=b"

Now, writing the code.

Start with:

export function parseQuery(qs: string): Record<string, string | string[]> {
    // Remove leading '?'
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    // Split into pairs
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        const parts = pair.split('=', 2);
        let key = parts[0];
        let value = parts[1] || '';
        // Process key and value
        key = key.replace(/\+/g, ' ').decodeURIComponent();
        value = value.replace(/\+/g, ' ').decodeURIComponent();
        // Add to result
        if (result[key] === undefined) {
            result[key] = [value];
        } else {
            (result[key] as string[]).push(value);
        }
    }
    return result;
}

Wait, but decodeURIComponent can throw if there are invalid sequences. But the problem doesn't mention error handling, so we can assume input is valid.

Testing the code:

For qs = "a=b&c=d", it should return { a: "b", c: "d" }.

Another case: qs = "a=+", which becomes key "a", value "+" → replace '+' with space → " ", then decodeURIComponent → " ".

Another case: qs = "a=b+c", split into key "a", value "b+c". Replace '+' → "b c", decodeURIComponent → "b c".

Yes.

What about qs = "?a=b"? query becomes "a=b", same as before.

What about qs = "a=" → key "a", value "" → processed as "".

What about qs = "a=a&a=b" → result is { a: ["a", "b"] }.

Looks good.

So the code should work.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        const parts = pair.split('=', 2);
        let key = parts[0];
        let value = parts[1] || '';
        key = key.replace(/\+/g, ' ').decodeURIComponent();
        value = value.replace(/\+/g, ' ').decodeURIComponent();
        if (result[key] === undefined) {
            result[key] = [value];
        } else {
            (result[key] as string[]).push(value);
        }
    }
    return result;
}
```