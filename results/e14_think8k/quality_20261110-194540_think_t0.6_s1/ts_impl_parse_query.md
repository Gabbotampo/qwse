<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or string arrays. Let me think about the requirements step by step.

First, the function should ignore any leading '?'. So if the input starts with '?', we need to remove it. Then, the query string is split by '&' into pairs. Each pair is a key-value pair separated by '='. But if there's no '=', the key gets an empty string as value.

So, for each pair in the split, I need to split on the first '='. For example, "key=value" becomes key and value. If the pair is "key", then value is empty.

Also, empty pairs should be skipped. So if a pair is empty after splitting, we ignore it.

Then, both key and value need to be decoded with decodeURIComponent, replacing '+' with space. Wait, the problem says: decodeURIComponent after replacing '+' with space. So first replace '+' with ' ', then decodeURIComponent?

Wait, the description says: "decoded with decodeURIComponent after replacing '+' with a space." So the steps are: take the key and value, replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+val", it becomes "key val" after replacing '+', then decodeURIComponent (which would do nothing if there are no other encoded characters).

So the process for each key-value pair:

1. Split the pair into key and value parts by the first '='.
2. Replace '+' with space in both key and value.
3. DecodeURIComponent on both.
4. Handle cases where key is missing '=' (so value is empty string).
5. Collect all values for each key into an array if there are duplicates.

So, the steps for the function:

- Remove leading '?' if present.
- Split the string into parts by '&'.
- For each part:
   - Split into key and value by first '='.
   - If there's no '=', then value is empty.
   - Replace '+' with space in key and value.
   - DecodeURIComponent on key and value.
   - Add to the result object: if key exists, push value to array, else set as single value.

Now, how to split on the first '='. In TypeScript, for a string s, splitting on the first '=' can be done with split('=')[0] and split('=')[1], but need to handle cases where there's no '='.

So for each part:

const parts = part.split('=');
const key = parts[0] || '';
const value = parts[1] || '';

Then process key and value.

Also, empty parts should be skipped. So if the part is an empty string after splitting, we ignore it.

So, for each part in the split by '&', check if it's non-empty. Then process it.

Now, the code structure:

function parseQuery(qs: string): Record<string, string | string[]> {
   const result: Record<string, string | string[]> = {};
   // process qs
   const query = qs.startsWith('?') ? qs.slice(1) : qs;
   const pairs = query.split('&');
   for (const pair of pairs) {
      if (pair === '') continue;
      const parts = pair.split('=');
      const key = parts[0];
      const value = parts[1];
      // process key and value
      const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
      const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
      // add to result
      if (result.hasOwnProperty(key)) {
         // if key exists, push to array
         if (Array.isArray(result[key])) {
            result[key].push(decodedValue);
         } else {
            result[key] = [result[key], decodedValue];
         }
      } else {
         result[key] = decodedValue;
      }
   }
   return result;
}

Wait, but the key and value are split by the first '='. So for a pair like 'a=b=c', split on first '=' gives parts[0] = 'a', parts[1] = 'b=c'. So the value is 'b=c', which is correct.

So the code above handles that.

But in the code, for the key and value, we have to replace '+' with space first, then decodeURIComponent.

Yes.

Testing some cases:

Case 1: 'a=1' → key 'a', value '1'.

Case 2: 'a' → key 'a', value is empty string.

Case 3: 'a+1=2' → key is 'a 1', value '2'.

Case 4: 'a=1&b=2' → result is {a: '1', b: '2'}.

Case 5: 'a=1&a=2' → {a: ['1', '2']}.

Edge cases: empty string, leading '?', trailing '&', etc.

For example, qs is '?a=1&b=2', the code will process 'a=1&b=2'.

Another case: qs is 'a=1&', which splits into ['a=1', ''] → the second part is skipped.

Now, the code uses hasOwnProperty, but in TypeScript, for a Record, it's okay.

But in the code, result is initialized as an empty object. For each key, check if it exists.

But for the initial case, when the key is not present, we set it directly. If it is present, we check if it's an array and push, else convert to array.

Yes.

Now, the code should handle all the cases.

Now, write the code.

Also, note that the function returns a Record<string, string | string[]>, which is correct.

So, the code should be:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts[1];
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result.hasOwnProperty(key)) {
            if (Array.isArray(result[key])) {
                result[key].push(decodedValue);
            } else {
                result[key] = [result[key], decodedValue];
            }
        } else {
            result[key] = decodedValue;
        }
    }
    return result;
}

Wait, but the key and value are parts[0] and parts[1], which for a pair like 'a', parts[0] is 'a', parts[1] is undefined. So value is undefined, which when decodedValue is decodedURIComponent(undefined.replace(...)), which would be undefined. Then, in the code, decodedValue is undefined. But in the problem statement, a key without '=' gets value "".

So in the code, when parts[1] is undefined, value is undefined, then decodedValue is decodeURIComponent(undefined.replace(...)), which is decodeURIComponent(undefined), which is undefined. But according to the problem, it should be an empty string.

Ah, right! So in the code, for the value part, if parts[1] is undefined, then value is an empty string.

So in the code, we should set value to parts[1] || ''.

Similarly for key, but the key is parts[0], which could be empty if the pair is like '=value'.

Wait, the problem says that empty pairs are skipped. So for a pair like '', it's skipped. But for a pair like 'a=', then parts[0] is 'a', parts[1] is ''.

So in the code, for the value, parts[1] is undefined, so value is parts[1] || ''.

So in the code, the value should be parts[1] || ''.

Similarly for the key, parts[0] could be empty if the pair is like '=value'.

So, in the code, for key, parts[0] is parts[0], which could be empty. For example, the pair is '=value', then key is '', value is 'value'.

So the code should handle that.

So, in the code, the key is parts[0], and value is parts[1] || ''.

So, in the code, the lines:

const key = parts[0];
const value = parts[1] || '';

But in the code above, the value is parts[1], which is undefined. So the code should be:

const value = parts[1] || '';

So, in the code, the line:

const value = parts[1] || '';

Yes.

So, in the code:

for (const pair of pairs) {
    if (pair === '') continue;
    const parts = pair.split('=');
    const key = parts[0];
    const value = parts[1] || '';
    // process key and value
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
    ...
}

Yes.

So, that's the correct approach.

Now, testing for a pair like 'a', parts[1] is undefined, so value is '', which is correct.

So, the code should be adjusted accordingly.

So, the corrected code is:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts[1] || '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result.hasOwnProperty(key)) {
            if (Array.isArray(result[key])) {
                result[key].push(decodedValue);
            } else {
                result[key] = [result[key], decodedValue];
            }
        } else {
            result[key] = decodedValue;
        }
    }
    return result;
}

Yes. Now, this should handle all the cases.

For example, if the pair is 'a', then value is '', decodedValue is decodeURIComponent('' replaced + with space, which is empty string.

Another case: pair is 'a+b=c', split into parts[0] = 'a+b', parts[1] = 'c'. decodedKey is 'a b', decodedValue is 'c'.

Yes.

So this code should meet all the requirements.
</think>

```ts
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts[1] || '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result.hasOwnProperty(key)) {
            if (Array.isArray(result[key])) {
                result[key].push(decodedValue);
            } else {
                result[key] = [result[key], decodedValue];
            }
        } else {
            result[key] = decodedValue;
        }
    }
    return result;
}
```