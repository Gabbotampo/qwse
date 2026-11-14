<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string and returns a Record with string keys and values that are either strings or string arrays. Let me think about how to approach this.

First, the input is a query string. The function should ignore any leading '?'. So I'll start by checking if the input starts with '?', and if so, remove it. Then split the string by '&' to get each key-value pair.

Each pair is separated by '&'. For each pair, I need to split into key and value by the first '='. So for a pair like "key=value", split on '=' once. If there's no '=', then the value is an empty string.

Then, I have to decode both key and value using decodeURIComponent, replacing '+' with spaces. Wait, the description says that after replacing '+' with space, then decodeURIComponent. Or is it the other way around? Let me check the problem statement again.

The problem says: Both key and value are decoded with decodeURIComponent after replacing '+' with a space. So the steps are: replace '+' with space, then decodeURIComponent.

Wait, the exact wording is: "decoded with decodeURIComponent after replacing '+' with a space." So the order is first replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+val", it becomes "key val" after replacing '+' with space, then decodeURIComponent. But wait, maybe the key is "key+val=another", so the key part is "key val", and the value is "another".

So for each key-value pair, split into key and value parts. Then process each part by replacing '+' with space, then decodeURIComponent.

So for each pair, split into key and value parts. Then process key and value.

Now, handling empty pairs: empty pairs are skipped. So if a pair is like "", then it's skipped. So when splitting by '&', if a part is empty, we ignore it.

Also, if a key appears multiple times, it should be an array of values. So we need to collect all the values for each key in order.

So the steps are:

1. Remove leading '?' if present.
2. Split the string by '&' into parts.
3. For each part, split into key and value by the first '='.
4. For each key and value, process them by replacing '+' with space, then decodeURIComponent.
5. If the key is present multiple times, collect all the values into an array.
6. Return the object with keys and their values.

Let me think about how to split the key and value. For a part like "key=val", split into key and value. For "key", split into key and empty string. For "key=val1&key=val2", split each part.

So for each part, split on the first '='. So using split('=') and take the first element as key, the rest as value. If there's no '=', then the value is empty string.

So for example, part.split('=') gives an array. The first element is the key, and the rest joined with '&' is the value? Or the rest is the value. Wait, if there are multiple '=' signs, the first one is the separator. So for "key=val1=val2", the key is "key", value is "val1=val2".

So for each part, split into key and value parts. So for each part, split on the first '='. So split on '=' once. So part.split('=', 2) would split into key and value parts. If there's no '=', then the value is empty.

So for each part, split into key and value parts.

Then, process key and value by replacing '+' with space, then decodeURIComponent.

Wait, the problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So for example, if the key is "key+val", then replace '+' with space to get "key val", then decodeURIComponent. But if the key is "key%20val", then decodeURIComponent would turn it into "key val".

So the steps for each key and value are:

key = part.split('=')[0], value = part.split('=')[1] (if exists, else empty string)

Then, process key and value:

key = key.replace(/\+/g, ' ')
key = decodeURIComponent(key)

Same for value.

Wait, the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So the order is first replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+val", then after replacing '+' with space, it's "key val", then decodeURIComponent would leave it as is. But if the key is "key+val%20", then after replacing '+' with space, it's "key val%20", then decodeURIComponent would turn it into "key val " (space and then %20 becomes space).

So the processing steps for each key and value are:

For each part:

split into keyStr and valueStr.

Then, key = keyStr.replace(/\+/g, ' ').decodeURIComponent()

Same for valueStr.

Wait, no. Wait, the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So the key and value are processed as follows:

key = decodeURIComponent(keyStr.replace(/\+/g, ' '))

value = decodeURIComponent(valueStr.replace(/\+/g, ' '))

Wait, no. Wait, the problem says that key and value are decoded with decodeURIComponent after replacing '+' with space. So for example, if the key is "key+val", then replace '+' with space to get "key val", then decodeURIComponent. But if the key is "key%2Bval", then decodeURIComponent would turn it into "key+val", then replace '+' with space.

Wait, the problem says that the key and value are decoded with decode toURIComponent after replacing '+' with space. So the order is: first replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+val", then the key is processed as:

"key+val" → replace '+' with space → "key val" → decodeURIComponent → "key val".

But if the key is "key%2Bval", then decodeURIComponent would turn it into "key+val", then replace '+' with space → "key val".

So the steps for processing key and value are:

keyStr = part.split('=')[0], valueStr = part.split('=')[1] (or empty string)

Then, key = decodeURIComponent(keyStr.replace(/\+/g, ' '))

Same for value.

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with a space. So the key and value are both processed in the same way.

So for each key and value, we first replace '+' with space, then decodeURIComponent.

So the code for processing key and value would be:

function process(str: string): string {
    return decodeURIComponent(str.replace(/\+/g, ' '));
}

Then, for each part, split into key and value parts.

Now, let's think about the code structure.

The function parseQuery takes a qs string. So first, remove the leading '?'.

So, let's start by trimming the leading '?'.

const query = qs.replace(/^$/, '');

Wait, no. The input could be like "key=val", or "?key=val", or "key=val?another".

Wait, the problem says that the optional leading '?' is ignored. So if the input starts with '?', we remove it. So:

const query = qs.replace(/^$/, '');

Wait, no, the code would be:

const queryStr = qs.startsWith('?') ? qs.slice(1) : qs;

But maybe better to use replace.

So:

const queryStr = qs.replace(/^$/, '');

Wait, no, the code would be:

const queryStr = qs.replace(/^$/, '');

Wait, the replace method can take a regex. So to remove the leading '?', we can do:

const queryStr = qs.replace(/^$/, '');

Wait, no, the correct regex is /^$/, which matches the start of the string. So, for example, if the input is "?key=val", then replace /^$/ with empty string, which removes the leading '?'.

So the code would be:

const queryStr = qs.replace(/^$/, '');

But wait, the replace method replaces the first occurrence. So if the input is "?key=val", then replace(/^$/, '') would remove the leading '?'. But if there are other '?' in the string, they are left as is.

Yes, that's correct. Because the leading '?' is the one to be removed.

Once we have the queryStr, split into parts by '&'.

Then, for each part, split into key and value.

But some parts may be empty. For example, if the query is "a&", then splitting by '&' gives ["a", ""]. So we need to skip empty parts.

So for each part in queryStr.split('&'), if the part is empty, skip it.

So:

const parts = queryStr.split('&');

Then for each part in parts:

if (part === '') continue;

Then, split into key and value.

So for each part, split on the first '='. So:

const [keyStr, valueStr] = part.split('=', 2);

If there's no '=', then valueStr is undefined. So in that case, valueStr is empty string.

So:

const [keyStr, valueStr] = part.split('=', 2);

But if part is "key", then split into ["key", undefined], so valueStr is undefined. So we need to handle that.

So for each key and value, we can do:

const key = keyStr ? process(keyStr) : '';
const value = valueStr ? process(valueStr) : '';

Wait, no. Wait, the keyStr is the first part, and valueStr is the second part. So for example, if part is "key=val", split into ["key", "val"], so keyStr is "key", valueStr is "val".

If part is "key", split into ["key", undefined], so valueStr is undefined. So the value is empty string.

So, for each part, split into keyStr and valueStr. Then process both.

So, for each key and value, we process them as follows.

Now, collect the key-value pairs into an object. For each key, if it's already present, add the value to an array. Otherwise, set it as a string.

So, we can use a Map to track the keys and their values.

But since the order of appearance is important, for multiple values, we need to collect them in order.

So, the code could be:

const result: Record<string, string | string[]> = {};

for (const part of parts) {
    if (part === '') continue;
    const [keyStr, valueStr] = part.split('=', 2);
    const key = process(keyStr);
    const value = process(valueStr || '');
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

Wait, but the initial value for the key could be a string, and when another value is added, it becomes an array.

So, for example, if a key appears once, it's a string. If it appears again, it's an array.

But in TypeScript, the Record type is a mapping from string to string | string[].

So, the code would need to handle that.

So, the code would be:

function parseQuery(qs: string): Record<string, string | string[]> {
    const queryStr = qs.replace(/^$/, '');
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue;
        const [keyStr, valueStr] = part.split('=', 2);
        const key = process(keyStr);
        const value = process(valueStr || '');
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

But wait, the process function is not defined yet. So we need to define it.

Wait, the process function is to take a string and return the processed value (replace '+' with space, then decodeURIComponent).

So, the process function would be:

function process(str: string): string {
    return decodeURIComponent(str.replace(/\+/g, ' '));
}

But since we can't have helper functions inside the parseQuery function (unless we define them inside), but since the code is in a module, perhaps we can define process as a helper function inside parseQuery.

But in TypeScript, functions can be nested. So, the code would be:

function parseQuery(qs: string): Record<string, string | string[]> {
    function process(str: string): string {
        return decodeURIComponent(str.replace(/\+/g, ' '));
    }

    const queryStr = qs.replace(/^$/, '');
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue;
        const [keyStr, valueStr] = part.split('=', 2);
        const key = process(keyStr);
        const value = process(valueStr || '');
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

Wait, but in the case where the valueStr is undefined, we have to process an empty string. Because if the part is "key", then valueStr is undefined, so valueStr || '' is ''. So process('') is the value.

But what if the part is "key=val"? Then valueStr is 'val', which is processed.

Yes.

Now, test some cases.

Case 1: qs is "key=val".

Split into parts ["key=val"].

Split into keyStr = 'key', valueStr = 'val'.

Process key: decodeURIComponent('key') → 'key'.

Process value: decodeURIComponent('val') → 'val'.

So result is { key: 'val' }.

Case 2: qs is "key".

Split into parts ["key"].

Split into keyStr = 'key', valueStr is undefined. So valueStr || '' is ''. Process that to get empty string.

So result is { key: '' }.

Case 3: qs is "key=val1&key=val2".

Split into parts ["key=val1", "key=val2"].

First part: key is 'key', value 'val1'.

Second part: key is 'key', value 'val2'.

So result is { key: ['val1', 'val2'] }.

Case 4: qs is "key+val=another+val".

Process keyStr: "key+val" → replace '+' with space → "key val" → decodeURIComponent → "key val".

valueStr is "another+val" → replace '+' with space → "another val" → decodeURIComponent → "another val".

So the result is { "key val": "another val" }.

Case 5: qs is "a+b=c+d".

Processing keyStr "a+b" becomes "a b", valueStr "c+d" becomes "c d".

So the result is { "a b": "c d" }.

Another case: qs is "a=1&a=2".

Split into parts ["a=1", "a=2"].

First part: key is 'a', value '1'.

Second part: key 'a', value '2'.

So result is { a: ['1', '2'] }.

Now, what about empty parts? For example, qs is "a&".

Split into ["a", ""]. The second part is empty, so skipped.

So result is { a: '...' }.

Now, what about a key with no value? Like "key".

So the value is processed as empty string.

So the key is 'key', value is empty string.

Now, what about a key that is empty? Like "=&key=val".

Split into parts ["", "key=val"].

The first part is empty, so skipped. The second part is processed.

So the key is processed as "" (empty string), value is processed as "val".

So the result has an empty string as key, with value 'val'.

So the code handles that.

Now, what about the leading '?'? For example, qs is "?key=val".

After replacing leading '?', queryStr is "key=val".

So the code processes that as before.

Now, the code seems correct.

But let's check the code again.

The code uses the split on '=', with 2 parts. So for a part like "key=val=val", the split would be ["key", "val=val"].

So the code processes that correctly.

Now, the code is written in TypeScript. The function parseQuery returns a Record<string, string | string[]>, which is correct.

Now, the code uses decodeURIComponent, which is a built-in function.

The code uses the replace method with a regex to replace '+' with space.

So, the code should be correct.

Now, the code must be written as a TypeScript module, which exports the parseQuery function.

So the code should be:

export function parseQuery(qs: string): Record<string, string | string[]> {
    function process(str: string): string {
        return decodeURIComponent(str.replace(/\+/g, ' '));
    }

    const queryStr = qs.replace(/^$/, '');
    const parts = queryStr.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue;
        const [keyStr, valueStr] = part.split('=', 2);
        const key = process(keyStr);
        const value = process(valueStr || '');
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

Wait, but the code uses the replace method with /^$/, which is a regex. So the code is correct.

Now, the code uses the split on '=', with 2 parts. So for a part that has multiple '=' signs, it splits into key and the rest.

Yes.

Now, the code uses the process function inside parseQuery. That's allowed in TypeScript.

So this should be the correct code.

Let me check if there are any errors.

The code uses the split on '=', 2 parts. So the code is correct.

The code uses the process function. For example, in the case where valueStr is undefined, it's processed as empty string.

Yes.

Now, the code uses the split on '&' and skips empty parts.

Yes.

So the code should handle all cases correctly.
</think>

```typescript
export function parseQuery(qs