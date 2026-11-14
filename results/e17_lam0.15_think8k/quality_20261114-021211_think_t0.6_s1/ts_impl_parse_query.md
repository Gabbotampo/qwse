<think>
Okay, I need to write a TypeScript module that exports a function called parseQuery. The function takes a string qs and returns a Record with string keys and values that are either string or string array. Let me think about how to approach this.

First, the query string might start with a '?', so I should remove that if present. So I'll start by checking if the string starts with '?', and if so, slice it off. Then split the remaining string by '&' to get each key-value pair.

But wait, empty pairs should be skipped. So after splitting, I need to filter out any empty strings. For example, if there's an '&' at the end, that would create an empty string in the array.

Then for each pair, split it into key and value by the first '='. So I can split on '=' once. If there's no '=', then the value is empty string. So for each pair, split into parts, and if there's only one part, the value is empty.

Then decode both key and value. The decoding process is to replace '+' with space first, then decodeURIComponent. Oh right, because decodeURIComponent replaces '+' with space, but maybe the problem wants to replace '+' first? Let me check the problem statement.

The problem says: Both key and value are decoded with decodeURIComponent after replacing '+' with a space. So the steps are: replace '+' with space in the key and value, then apply decodeURIComponent. Wait, or is it that the entire decoding is done by decodeURIComponent, but first replace '+' with space? Let me read again.

"A key without '=' gets the value "". Both key and value are decoded with decodeURIComponent after replacing '+' with a space."

So the process is: for key and value, first replace '+' with space, then decodeURIComponent. So for example, if the key is "key+value", after replacing '+' with space, it becomes "key value", then decodeURIComponent would do nothing since it's already decoded. Wait, no. Wait, decodeURIComponent is applied after replacing '+' with space. So the steps are:

For the key and value strings:

1. Replace all '+' with space.
2. Then apply decodeURIComponent.

So for example, if the original key is "hello+world", after replacing '+' with space, it becomes "hello world", then decodeURIComponent would leave it as "hello world". But if the key was "hello%20world", then decodeURIComponent would turn it into "hello world", and the '+' replacement is not needed. But according to the problem, we first replace '+' with space, then decode. So even if there are '+' signs, they are replaced before decoding.

So I need to process each key and value by first replacing '+' with space, then decoding.

So for each key-value pair:

Split into key and value parts. If there's no '=', then value is empty.

Then process key and value:

key = key.replace(/\+/g, ' ').replace(/%20/g, ' ') ? Wait, no. Wait, the problem says that both are decoded with decodeURIComponent after replacing '+' with space. So the steps are: replace '+' with space in the original string, then apply decodeURIComponent. So for example, if the key is "a+b", then replace '+' with space gives "a b", then decodeURIComponent would leave it as "a b". But if the key is "a%2Bb", then replacing '+' with space would not affect it, then decodeURIComponent would turn it into "a+b".

Wait, the problem says that the decoding is done after replacing '+' with space. So the order is: replace '+' with space, then decodeURIComponent.

So for the key and value, we do:

processedKey = decodeURIComponent(key.replace(/\+/g, ' '))

Same for the value.

So that's the decoding step.

Now, for the key-value pairs, if the same key appears multiple times, we need to collect them into an array. So we can use a Map or an object, and for each key, if it's already present, push the new value into the array.

So the steps:

1. Remove leading '?' if present.

2. Split the string by '&' into pairs.

3. Filter out empty pairs.

4. For each pair:

   a. Split into key and value by the first '='.

   b. If there's no '=', then value is empty.

   c. Decode key and value as per the steps.

   d. Add to the result object. If the key already exists, append the value to the array.

So let's code this.

First, handle the leading '?'. So:

const query = qs.startsWith('?') ? qs.slice(1) : qs;

Then split into pairs:

const pairs = query.split('&').filter(pair => pair.length > 0);

Then for each pair in pairs:

Split into key and value. How to split on the first '='?

We can split using split('=', 2), which splits into two parts at the first '='.

So for example, 'key=value' becomes ['key', 'value'].

If the pair is 'key', then split into ['key', ''].

So:

for (const pair of pairs) {
  const [keyPart, valuePart] = pair.split('=', 2);
  const key = keyPart;
  const value = valuePart || '';
}

Then decode key and value:

const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So that's correct.

Then, add to the result. So we can use a Record<string, string | string[]>.

We can create an object, and for each key, if it's already present, push the value into the array. Otherwise, set it as a single-element array or a string.

So:

const result: Record<string, string | string[]> = {};

for (const pair of pairs) {
  // ... processing as above
  const key = decodedKey;
  const value = decodedValue;

  if (result[key]) {
    if (Array.isArray(result[key])) {
      result[key].push(value);
    } else {
      result[key] = [result[key], value];
    }
  } else {
    result[key] = value;
  }
}

Wait, but the initial value could be a string. So when we have the same key again, we need to convert it to an array. So for example, if the first time it's a string, then the second time, we push to array.

So the code above does that.

But wait, what if the key is added multiple times? For example, first time, it's a string, then second time, it's an array. So the code checks if the existing value is an array. If not, it converts it to an array and adds the new value.

But in TypeScript, the type is Record<string, string | string[]>, so that's okay.

Now, let's put it all together.

The function:

export function parseQuery(qs: string): Record<string, string | string[]> {
  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&').filter(pair => pair.length > 0);
  const result: Record<string, string | string[]> = {};

  for (const pair of pairs) {
    const [keyPart, valuePart] = pair.split('=', 2);
    const key = keyPart.replace(/\+/g, ' ').replace(/%20/g, ' '); // Wait, no, the key is processed as decodeURIComponent after replacing '+' with space. Wait, no, the key is split from the pair, then we process the key and value.

    Wait, the keyPart and valuePart are the parts before and after the first '='. So for the key, we need to replace '+' with space and then decodeURIComponent. Similarly for the value.

    So:

    const decodedKey = decodeURIComponent(keyPart.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(valuePart ? valuePart.replace(/\+/g, ' ') : '');

    Wait, for valuePart, if it's not present, then value is empty string. So:

    const value = valuePart || '';
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    But wait, the valuePart could be undefined if there's no '=', so we need to handle that.

    So:

    const [keyPart, valuePart] = pair.split('=', 2);
    const key = keyPart;
    const value = valuePart || '';
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    Then, add to result.

    So the code:

    for (const pair of pairs) {
      const [keyPart, valuePart] = pair.split('=', 2);
      const key = keyPart;
      const value = valuePart || '';
      const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
      const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

      if (result[decodedKey]) {
        if (Array.isArray(result[decodedKey])) {
          result[decodedKey].push(decodedValue);
        } else {
          result[decodedKey] = [result[decodedKey], decodedValue];
        }
      } else {
        result[decodedKey] = decodedValue;
      }
    }

    Wait, but the key and value are decoded. So the decodedKey is the processed key, and decodedValue is the processed value.

    That should be correct.

    Let me test some examples.

    Example 1: qs = "a=1&b=2"

    After splitting, pairs are ["a=1", "b=2"]

    For first pair: keyPart is "a", valuePart is "1"

    decodedKey: decodeURIComponent("a".replace('+', ' ')) → "a"

    decodedValue: decodeURIComponent("1".replace('+', ' ')) → "1"

    So result becomes {a: "1"}

    Second pair: keyPart "b", valuePart "2" → decodedKey "b", value "2" → result is {a: "1", b: "2"}

    Example 2: qs = "a+plus=3&b=4"

    After processing keyPart "a+plus" → replace '+' with space → "a plus", then decodeURIComponent → "a plus" (since there's no %20, etc.)

    valuePart "3" → decodedValue "3"

    So result has a: "3"

    Then b: "4"

    Example 3: qs = "a=1&b=2&a=3"

    Then the result for a is ["1", "3"]

    Now, what about a key without '='?

    Example 4: qs = "a"

    Then keyPart is "a", valuePart is undefined → value is empty string.

    decodedKey is "a" (since replace '+' with space, then decodeURIComponent. If there's no '+', then it's just decodeURIComponent, which does nothing.

    decodedValue is decodeURIComponent of empty string → empty string.

    So result is {a: ""}

    Another example: qs = "a+b=c"

    keyPart is "a+b", valuePart is "c"

    decodedKey: replace '+' with space → "a b", then decodeURIComponent → "a b"

    decodedValue: "c" → "c"

    So result is { "a b": "c" }

    What about if the key has a '+' in it, but not as part of the value?

    For example, "key+value=123" → keyPart is "key+value", which is replaced to "key value", then decoded. So the key is "key value".

    So that's correct.

    Now, the code needs to handle all these cases.

    Also, the problem says that empty pairs are skipped. So if the query string is "a&", then split into ["a", ""], and filter out the empty string, so only "a" is processed.

    Now, the code uses filter(pair => pair.length > 0), which is correct.

    So putting it all together.

    Now, the code:

    export function parseQuery(qs: string): Record<string, string | string[]> {
      const query = qs.startsWith('?') ? qs.slice(1) : qs;
      const pairs = query.split('&').filter(pair => pair.length > 0);
      const result: Record<string, string | string[]> = {};

      for (const pair of pairs) {
        const [keyPart, valuePart] = pair.split('=', 2);
        const key = keyPart;
        const value = valuePart || '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

        if (result[decodedKey]) {
          if (Array.isArray(result[decodedKey])) {
            result[decodedKey].push(decodedValue);
          } else {
            result[decodedKey] = [result[decodedKey], decodedValue];
          }
        } else {
          result[decodedKey] = decodedValue;
        }
      }

      return result;
    }

    Wait, but the key and value are processed with replace(/\+/g, ' ') before decoding. So that's correct.

    Let me check if the code handles the case where the key or value has '+' in it. For example, key is "a+b", which becomes "a b" after replace, then decodeURIComponent. If the key was "a%2Bb", then replace '+' with space would not affect it, then decodeURIComponent would turn it into "a+b".

    So the code is correct.

    Now, testing the case where the same key appears multiple times.

    For example, "a=1&a=2" → the result should be {a: ["1", "2"]}.

    In the code, the first time, result[decodedKey] is set to "1". Then the second time, since it's already present, it checks if it's an array. It's not, so it converts it to an array and pushes "2". So the result is [ "1", "2" ].

    Yes.

    Another case: "a=1&b=2&a=3" → a is an array with ["1", "3"].

    So the code seems correct.

    Now, the code uses the split('=', 2) which splits into two parts. So even if there are multiple '=', the first one is used. That's correct.

    So I think this should work.

    Now, the problem says to use only plain TypeScript, no imports, enums, etc. So this code is okay.

    So the final code is as written.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&').filter(pair => pair.length > 0);
  const result: Record<string, string | string[]> = {};

  for (const pair of pairs) {
    const [keyPart, valuePart] = pair.split('=', 2);
    const key = keyPart;
    const value = valuePart || '';
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    if (result[decodedKey]) {
      if (Array.isArray(result[decodedKey])) {
        result[decodedKey].push(decodedValue);
      } else {
        result[decodedKey] = [result[decodedKey], decodedValue];
      }
    } else {
      result[decodedKey] = decodedValue;
    }
  }

  return result;
}
```