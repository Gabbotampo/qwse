<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the input is a query string. The function should ignore any leading '?'. So, I'll start by checking if the string starts with '?', and if so, remove it. Then split the string by '&' to get each key-value pair.

Each pair is split into key and value by the first '='. So for each part, split on '=' once. If there's no '=', the value is an empty string. Then, decode both key and value using decodeURIComponent, replacing '+' with space. Wait, the problem says to replace '+' with space before decoding? Or after? Let me check the description again.

The description says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So first replace '+' with space, then decodeURIComponent.

So for each key and value, first replace '+' with ' ', then decodeURIComponent.

So for example, if the key is "key+value", it becomes "key value" after replacement, then decoded.

Now, for each pair, we need to process them. Then, collect them into a record. If a key appears multiple times, we need to collect all values in an array, preserving order.

So, the steps are:

1. Remove leading '?' if present.
2. Split by '&' to get each pair.
3. For each pair:
   a. Split into key and value by first '='.
   b. If there's no '=', value is empty string.
   c. Replace '+' with space in key and value.
   d. Decode with decodeURIComponent.
4. Collect into a record, handling duplicates by putting values into an array.

Let me think about how to split the pair. For example, "key=value" becomes key and value. But if there's multiple '=', like "key=value1=value2", the first '=' is the split point. So key is "key", value is "value1=value2".

So, for each part, split on the first '='. So using split('=')[0] and split('=')[1], but if there's no '=', then split gives an array of length 1. So for that case, the value is empty string.

So, for each part in the split by '&', process as follows:

Let me think about code structure.

First, process the input string:

const query = qs.replace(/^$/, ''); // Wait, no, the leading '?' is optional. So first, remove the leading '?', if any.

So, let's take the input qs, and if it starts with '?', remove it. So:

const queryStr = qs.replace(/^$/, ''); // Wait, no. Wait, the input is the query string. For example, if the input is "?a=1&b=2", we need to remove the leading '?'. So:

let queryStr = qs;
if (queryStr.startsWith('?')) {
    queryStr = queryStr.slice(1);
}

Then split into parts by '&' to get each pair.

Then, for each part, split into key and value.

Now, for each part, split into key and value. So:

const parts = queryStr.split('&');

Then, for each part in parts:

const [keyPart, valuePart] = part.split('=', 2); // split into two parts at the first '='.

If there's no '=', then valuePart is undefined. So, if keyPart is the entire part, then value is empty string.

So, for each part:

let key = keyPart;
let value = valuePart || '';

Then, replace '+' with space in key and value.

Wait, the problem says: "key and value are decoded with decodeURIComponent after replacing '+' with a space."

So, first replace '+' with space, then decodeURIComponent.

So:

key = key.replace('+', ' ');
value = value.replace('+', ' ');

Then, decodeURIComponent.

So:

key = decodeURIComponent(key);
value = decodeURIComponent(value);

Wait, but the order is: replace '+' with space first, then decodeURIComponent. So yes.

So, for example, if the key is "key+value", then replacing '+' with space gives "key value", then decodeURIComponent (which would not change it if it's already decoded).

Now, collect all these into a record. For each key, if it's already present, add the value to an array. Otherwise, set the value as a string.

So, the function will return an object where each key maps to either a string (if it's unique) or an array of strings (if multiple values).

So, in TypeScript, the return type is Record<string, string | string[]>, which is correct.

So, the code structure would be:

function parseQuery(qs: string): Record<string, string | string[]> {
    // process
}

Now, let's implement this.

First, process the query string:

let queryStr = qs;
if (queryStr.startsWith('?')) {
    queryStr = query to slice(1);
}

Then split into parts by '&'.

Then, create an object (result: Record<string, string | string[]>).

Loop through each part in parts:

for (const part of parts) {
    // process part
}

For each part, split into key and value.

const [keyPart, valuePart] = part.split('=', 2);

But if there's no '=', then valuePart is undefined. So, for example, part is 'key', then keyPart is 'key', valuePart is undefined. So value is empty string.

So, key = keyPart.replace('+', ' ') and decodeURIComponent.

Same for value.

So, code:

const parts = queryStr.split('&');

const result: Record<string, string | string[]> = {};

for (const part of parts) {
    // split into key and value
    const [keyPart, valuePart] = part.split('=', 2);
    let key = keyPart;
    let value = value to valuePart || '';

    // replace '+' with space
    key = key.replace('+', ' ');
    value = value.replace('+', ' ');

    // decodeURIComponent
    key = decodeURIComponent(key);
    value = decodeURIComponent(value);

    // add to result
    if (result[key] === undefined) {
        result[key] = value;
    } else {
        // if key exists, add to array
        if (Array.isArray(result[key])) {
            result[key].push(value);
        } else {
            result[key] = [result[key], value];
        }
    }
}

Wait, but in TypeScript, the initial value is a string. So when adding the second occurrence, we need to convert it into an array.

So, the code for adding to the result is:

if (result[key] === undefined) {
    result[key] = value;
} else {
    if (Array.isArray(result[key])) {
        result[key].push(value);
    } else {
        result[key] = [result[key], value];
    }
}

But in the initial case, result[key] is a string. So, for the first occurrence, it's a string. For the second occurrence, we need to turn it into an array.

So, that's correct.

Now, let's test some edge cases.

Case 1: empty string. So, qs is empty. Then, the result is empty object.

Case 2: qs is "?a=1&b=2". After removing '?', it's "a=1&b=2". Split into ["a=1", "b=2"]. Each part is split into key and value. So key is "a", value is "1". Then decodeURIComponent. So the result is {a: "1", b: "2"}.

Case 3: a key with multiple values. Like "a=1&a=2". The result should be {a: ["1", "2"]}.

Case 4: a key without value. Like "a". Then the value is empty string. So the result is {a: ""}.

Case 5: a key with '+' in it. Like "key+value=1". After replacing '+' with space, key becomes "key value", then decoded. So the key is "key value".

Another case: "a=+b". The value is "+b" after replacing '+' with space becomes " b", then decoded. So the value is " b".

Now, let's code this.

Putting all together:

export function parseQuery(qs: string): Record<string, string | string[]> {
    let queryStr = qs;
    if (queryStr.startsWith('?')) {
        queryStr = queryStr.slice(1);
    }
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        const [keyPart, valuePart] = part.split('=', 2);
        let key = keyPart;
        let value = valuePart || '';

        key = key.replace('+', ' ');
        value = value.replace('+', ' ');

        key = decodeURIComponent(key);
        value = decodeURIComponent(value);

        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                result[key].push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }

    return result;
}

Wait, but in the case where the key is not present, we set it to value. But if the value is a string. Then, for multiple occurrences, we need to push to array.

Yes.

Now, check for empty pairs. The problem says "empty pairs are skipped". So, what's an empty pair? Like, if a part is empty, like if the query string is "&a=1", then the first part is empty. So, split by '&' gives ["", "a=1"]. Then, for the empty string part, keyPart is "", valuePart is undefined. So key is "" (empty string), value is empty string. So that would be added as an empty key with empty value. But according to the problem statement, empty pairs are skipped. So, perhaps we need to skip parts that are empty.

Wait, the problem says "empty pairs are skipped". So, a pair like "" (empty) is skipped. So, in the code, we need to check if part is empty. For example, if the query string is "a=&b=1", then the first part is "a=", which is processed, and the second part is "b=1".

But if the part is empty, like in the case of "&a=1", the first part is empty. So, that's an empty pair. So, we need to skip processing it.

So, in the loop, we should check if part is empty. If so, skip processing.

So, in the loop:

for (const part of parts) {
    if (part === '') continue;
    // process part
}

So, adding that condition.

So, the code becomes:

export function parseQuery(qs: string): Record<string, string | string[]> {
    let queryStr = qs;
    if (queryStr.startsWith('?')) {
        queryStr = queryStr.slice(1);
    }
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue;
        const [keyPart, valuePart] = part.split('=', 2);
        let key = keyPart;
        let value = valuePart || '';

        key = key.replace('+', ' ');
        value = value.replace('+', ' ');

        key = decodeURIComponent(key);
        value = decodeURIComponent(value);

        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                result[key].push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }

    return result;
}

That's better. Now, empty parts are skipped.

So, for example, if the query string is "&a=1", then the parts are ["", "a=1"], and the empty part is skipped. So the key is "a", value is "1".

Another case: "a=1&" would split into ["a=1", ""], and the empty part is skipped.

Now, this should handle empty pairs.

So, that's the code.

Let me test some examples.

Test case 1: qs is "a=1&b=2"

The code splits into ["a=1", "b=2"], processes each. The result is {a: "1", b: "2"}.

Test case 2: qs is "a=1&a=2" → {a: ["1", "2"]}.

Test case 3: qs is "a" → {a: ""}.

Test case 4: qs is "?a=1" → {a: "1"}.

Test case 5: qs is "a+value=1" → key is "a value", value is "1".

Test case 6: qs is "a=+b" → value is " +b" → decoded as " +b".

Test case 7: qs is "&a=1" → the first part is empty, skipped. Then "a=1" is processed. So result is {a: "1"}.

Test case 8: qs is "a=1&" → the part is "a=1" and then empty. The empty part is skipped. So result is {a: "1"}.

So, the code should handle all these cases.

Now, the function is written. Let me check the code again for any possible errors.

Yes, looks good. The code uses plain TypeScript, no imports, no enums, no namespaces. So, that should be correct.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    let queryStr = qs;
    if (queryStr.startsWith('?')) {
        queryStr = queryStr.slice(1);
    }
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue;
        const [keyPart, valuePart] = part.split('=', 2);
        let key = keyPart;
        let value = valuePart || '';

        key = key.replace('+', ' ');
        value = value.replace('+', ' ');

        key = decodeURIComponent(key);
        value = decodeURIComponent(value);

        if (result[key] === undefined) {
            result[key] = value;
        } else {
            if (Array.isArray(result[key])) {
                result[key].push(value);
            } else {
                result[key] = [result[key], value];
            }
        }
    }

    return result;
}
```