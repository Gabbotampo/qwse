<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either string or string[]. The function should parse a URL query string.

First, I'll start by handling the optional leading '?'. So, if the input starts with '?', I should remove it. So, I can check if qs starts with '?', then slice it off. But if it doesn't, just keep it as is.

Next, split the query string into pairs. The pairs are separated by '&'. So, split the string on '&' to get each key-value pair. But I need to ignore empty pairs. So, for each pair in the split array, if it's empty, skip it.

For each pair, split into key and value by the first '='. So, split on '='. The first part is the key, the rest is the value. But if there's no '=', then the key is the entire pair and the value is empty string.

Then, decode the key and value. The decoding needs to replace '+' with space first, then use decodeURIComponent. Wait, the problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So, first replace '+' with space, then decodeURIComponent.

So for key and value, process them as follows: replace '+' with ' ', then decodeURIComponent.

Once I have the key and value, I need to add them to the result object. If the key already exists, append the value to an array. If not, create a new array with the value.

Let me outline the steps:

1. Remove leading '?' if present.
2. Split into pairs by '&'.
3. For each pair:
   a. Split into key and value by first '='.
   b. Process key and value: replace '+' with space, decodeURIComponent.
   c. Add to the result object.
4. Return the result.

Now, handling the splitting. For splitting the pair into key and value, using split('='). For example, if the pair is 'key=val', split into ['key', 'val']. If the pair is 'key', split into ['key', ''].

So, for each pair, split on '='. The key is the first part, the value is the rest joined by '='. Because if there are multiple '=', the first one is the split.

Then, process the key and value.

Now, for the decoding:

For the key and value, replace '+' with ' ', then decodeURIComponent.

So, for example, if the key is 'key+val', after replacing '+' with ' ', it becomes 'key val', then decodeURIComponent would handle any other encoded characters.

Now, the result is a Record<string, string | string[]>. So, for each key, if it's already present, we push the value into the array. Otherwise, we set it as a new array with the value.

Let me think about the code structure.

Function parseQuery(qs: string): Record<string, string | string[]> {

First, process the qs:

let query = qs.startsWith('?') ? qs.slice(1) : qs;

Then, split into pairs:

const pairs = query.split('&');

Then, create an object (result) as a Record.

Initialize an empty object.

Then, for each pair in pairs:

if the pair is empty, skip.

Else:

split into key and value parts.

split on '='. So:

const parts = pair.split('=');

key = parts[0], value = parts.slice(1).join('=');

Then, process key and value.

For key:

const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));

Same for value:

const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

Then, add to the result.

Now, for the result:

If the key is already in the result, check if it's a string or array. If it's a string, convert to array and push. If it's an array, push the new value.

Else, set as a new array with the value.

So, in code:

const result: Record<string, string | string[]> = {};

for (const pair of pairs) {
    if (pair === '') continue;
    const parts = pair.split('=');
    const key = parts[0];
    const value = parts.slice(1).join('=');
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/+g, ' '));
    if (result[decodedKey] === undefined) {
        result[decodedKey] = [decodedValue];
    } else {
        if (Array.isArray(result[decodedKey])) {
            result[decodedKey].push(decodedValue);
        } else {
            result[decodedKey] = [result[decodedKey], decodedValue];
        }
    }
}

Wait, but in TypeScript, the result is a Record, so the initial value can be a string or array. So, for the first time, if the key is not present, set it as an array with the value. Otherwise, append.

But in the code above, when the key is not present, result[decodedKey] is set to [decodedValue], which is an array. If it's already present, check if it's an array, and push. If it's a string, convert to array and push.

But in the code, for the first case, result[decodedKey] is undefined. So, we set it to [decodedValue]. Then, for the next occurrences, we check if it's an array. If not, then it's a string, so we convert it to an array and push.

But what if the key was added as a string and then another value comes? For example, if a key appears twice, first time it's a string, then second time it's an array.

Yes, that's correct.

So, the code for handling the result:

if (result[decodedKey] === undefined) {
    result[decodedKey] = [decodedValue];
} else {
    if (Array.isArray(result[decodedKey])) {
        result[decodedKey].push(decodedValue);
    } else {
        result[decodedKey] = [result[decodedKey], decodedValue];
    }
}

But in TypeScript, when you assign to result[decodedKey], which is of type string | string[], you have to make sure that the code handles both cases.

Now, testing some cases.

Test case 1: 'a=1&b=2' → should return {a: '1', b: '2'}

Test case 2: 'a=1&a=2' → {a: ['1', '2']}

Test case 3: 'a' → {a: ''}

Test case 4: 'a+1=2' → key is 'a 1', value is '2'

Test case 5: 'a=1+2' → value is '1 2'

Now, code:

In the code, for the value part, the code uses parts.slice(1).join('='). So, if the pair is 'a=1+2', split into ['a', '1+2'], then value is '1+2', which after replacing '+' with space becomes '1 2', then decodeURIComponent.

But in the code, the value is processed as:

const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

Yes.

So, the code for processing the value is correct.

Now, the function returns the result.

Now, code:

export function parseQuery(qs: string): Record<string, string | string[]> {
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts.slice(1).join('=');
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = [decodedValue];
        } else {
            if (Array.isArray(result[decodedKey])) {
                result[decodedKey].push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }
    return result;
}

Wait, but in the code, for the value part, the original value is parts.slice(1).join('='), which is correct. For example, if the pair is 'a=b=c', then parts is ['a', 'b=c'], so value is 'b=c', which is correct.

Yes.

Now, check for empty pairs. For example, if the query is 'a&', then split into ['a', ''], which is handled by the code.

Yes, because pair is 'a&', split into ['a', ''] → value is '', then decodedValue is decodeURIComponent('') → ''.

So, the code handles that.

Another test case: 'a=' → key is 'a', value is '', decodedValue is ''.

Yes.

Another case: 'a=1&b=2&c=3' → returns {a: '1', b: '2', c: '3'}.

Another case: 'a=1&a=2' → {a: ['1', '2']}.

Now, what about keys with '=' in them? Like 'a=1&b=2' → key is 'a', value is '1', then 'b' and '2'.

Yes.

Now, the code uses decodeURIComponent after replacing '+' with space. So, the code is correct.

Now, the function returns the result.

Now, the code uses the Record type, which is correct.

Now, the code uses the function decodeURIComponent, which is a built-in function in TypeScript.

So, this code should work.

Now, check the code for the case where a key has multiple '=' in the value.

For example, 'key=val=val2' → split into ['key', 'val=val2'], value is 'val=val2', which is decoded as is. So, decodedValue is 'val=val2'.

Yes.

Another case: 'key+val=1+2' → decoded key is 'key val', value is '1 2'.

Yes.

So, the code should handle all cases.

Now, the code is written with plain TypeScript, no imports, no enums, no namespaces.

So, the code is correct.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&');
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        if (pair === '') continue;
        const parts = pair.split('=');
        const key = parts[0];
        const value = parts.slice(1).join('=');
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = [decodedValue];
        } else {
            if (Array.isArray(result[decodedKey])) {
                result[decodedKey].push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }
    return result;
}
```