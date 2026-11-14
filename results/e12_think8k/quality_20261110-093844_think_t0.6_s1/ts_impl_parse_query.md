<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about the requirements.

First, the query string might start with a '?', which we should ignore. So the first step is to remove any leading '?' from the input string. Then, split the string by '&' to get each key-value pair.

Each pair is separated by '&'. But some pairs might be empty, like if there's a '&' with nothing after it. Those should be skipped. So for each part in the split, we check if it's not empty.

For each key-value pair, split them by the first '='. So if the pair is "key=value", split into key and value. If there's no '=', then the key is the entire string and the value is empty string.

Then, both key and value need to be decoded with decodeURIComponent, replacing '+' with space. Wait, the problem says: decodeURIComponent after replacing '+' with space. So first replace '+' with ' ', then decodeURIComponent?

Wait, the description says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the process is: take the key and value, replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+val", it becomes "key val" after replacing '+', then decodeURIComponent. But wait, decodeURIComponent would handle any encoded characters. So the steps are: for key and value, first replace '+' with ' ', then decodeURIComponent.

So for each part:

Split into keyPart and valuePart.

Then process keyPart: replace '+' with ' ', then decodeURIComponent.

Same for valuePart.

But wait, the key and value are separated by the first '='. So for a pair like "key=val+ue", the key is "key", value is "val+ue". So process the value by replacing '+' with space, then decodeURIComponent.

So the steps for each pair:

1. Split into key and value parts by first '='.

So split on '=' once. For example, "key=val" becomes ["key", "val"], "key" becomes ["key", ""].

Then, process key and value:

key = keyPart.replace(/\+/g, ' ').decodeURIComponent()

value = valuePart.replace(/\+/g, ' ').decodeURIComponent()

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So the order is first replace '+' with space, then decodeURIComponent.

So for each part, we process them.

Now, for the function:

Start by stripping the leading '?', if present.

Then split by '&' into parts.

For each part, if it's empty, skip it.

Else, split into key and value parts.

Then, process key and value as per the steps.

Now, for the result, if a key appears multiple times, it should be an array of values in order.

So, we can use a Map to store the keys, and for each key, append the value to the array.

So the steps in code:

function parseQuery(qs: string): Record<string, string | string[]> {

    const result: Record<string, string | string[]> = {};

    // Remove leading '?'
    let query = qs.replace(/^[\?]/, '');

    // Split by '&'
    const pairs = query.split('&');

    for (const pair of pairs) {
        if (pair === '') continue;

        // Split into key and value by first '='
        const eqIdx = pair.indexOf('=');
        const keyPart = pair.slice(0, eqIdx);
        const valuePart = pair.slice(eqIdx + 1);

        // Process key and value
        const key = keyPart.replace(/\+/g, ' ').decodeURIComponent();
        const value = valuePart.replace(/\+/g, ' ').decodeURIComponent();

        // Add to result
        if (result[key] === undefined) {
            result[key] = value;
        } else {
            // If key exists, make it an array and push
            if (Array.isArray(result[key])) {
                (result[key] as string[]).push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }

    return result;
}

Wait, but in TypeScript, the decodeURIComponent is a function, so we need to call it. So for key, we have keyPart.replace(...) then decodeURIComponent.

So in code:

const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));

Same for value.

Wait, the keyPart is the part before the '='. So for example, if the pair is "key=val", keyPart is "key", valuePart is "val".

So the code for processing key and value would be:

const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
const value = decodeURIComponent(valuePart.replace(/\+/ to ' '));

Wait, but what if there's no '=' in the pair? Then valuePart is the empty string. So for example, if the pair is "key", then valuePart is empty, and value is decodeURIComponent('') which is empty string.

Yes, that's correct.

But in the code, for the pair "key", eqIdx is -1. So keyPart is pair (the whole string), valuePart is empty.

So the code for splitting into key and value parts:

const eqIdx = pair.indexOf('=');
const keyPart = pair.slice(0, eqIdx);
const valuePart = pair.slice(eqIdx + 1);

Yes.

Now, for the result, we need to handle multiple occurrences of the same key.

So for each key, if it's already in the result, we need to add the value to an array.

But in TypeScript, the result is a Record<string, string | string[]>. So for the first occurrence, it's a string. For subsequent, it's an array.

So in the code:

if (result[key] === undefined) {
    result[key] = value;
} else {
    if (Array.isArray(result[key])) {
        (result[key] as string[]).push(value);
    } else {
        result[key] = [result[key], value];
    }
}

Yes.

But in the initial code, the result is initialized as an empty object. So for each key, check if it exists.

Now, test cases.

Test case 1: qs is "a=1&b=2", should return {a: "1", b: "2"}.

Test case 2: qs is "a=1&a=2", returns {a: ["1", "2"]}.

Test case 3: qs is "a", returns {a: ""}.

Test case 4: qs is "a+val=1", key is "a val", value is "1".

Test case 5: qs is "a=val+ue", value is "val ue".

Test case 6: qs is "a=1&b=2&c", returns {a: "1", b: "2", c: ""}.

Also, leading '?' is ignored.

Now, code:

But in the code, the initial query is qs.replace(/^[\?]/, ''); which removes the leading '?'.

Yes.

Now, code:

But in TypeScript, the function is exported. So the code should be:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.replace(/^[\?]/, '');
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const eqIdx = pair.indexOf('=');
        const keyPart = pair.slice(0, eqIdx);
        const valuePart = pair.slice(eqIdx + 1);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = decodeURIComponent(valuePart.replace(/\+/g, ' '));
        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                (result[key] as string[]).push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }
    return result;
}

Wait, but in TypeScript, the decodeURIComponent is a function, so we need to call it. So the code is correct.

But in the code, the keyPart and valuePart are processed by replacing '+' with space first, then decodeURIComponent.

Yes.

Now, check for empty pairs. For example, if the query is "a&", then split into ["a", ""]. The second pair is "", which is skipped.

Yes.

Another case: "a=1&b=2&c=3" → correct.

Another case: "a=1&b=2&c" → c has value "".

Yes.

So the code should handle all cases.

Now, the code should be written as a module, but the function is exported. The code is written in TypeScript, no imports, no enums, etc.

So the code is correct.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.replace(/^[\?]/, '');
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const eqIdx = pair.indexOf('=');
        const keyPart = pair.slice(0, eqIdx);
        const valuePart = pair.slice(eqIdx + 1);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = decodeURIComponent(valuePart.replace(/\+/g, ' '));
        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                (result[key] as string[]).push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }
    return result;
}
```