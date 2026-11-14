<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or string arrays. The function needs to parse a URL query string. Let me think through the requirements step by step.

First, the query string may start with a '?', which should be ignored. So I should remove that if present. Then, the pairs are separated by '&'. Each pair is a key=value. But empty pairs should be skipped. So if there's an empty part after splitting by '&', we ignore it.

For each pair, split on the first '='. So if a key has no '=', the value is an empty string. Then, both key and value need to be decoded with decodeURIComponent, replacing '+' with space. Wait, the problem says decodeURIComponent after replacing '+' with space. Wait, the order is important here. So first replace '+' with space, then decodeURIComponent?

Wait, the problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the process is: take the key and value, replace '+' with space, then decodeURIComponent. Or is it that they are decoded with decodeURIComponent, and during that process, '+' is replaced with space? Because decodeURIComponent replaces '+' with space automatically. Wait, the standard decodeURIComponent function replaces '+' with space. So maybe the problem is saying that we should first replace '+' with space, then decodeURIComponent? Or is it that the decodeURIComponent is done, which includes replacing '+' with space?

Looking at the problem statement: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the steps are: take the key and value, replace '+' with space, then decodeURIComponent. Wait, but decodeURIComponent already does that. So maybe the problem is saying that we should first replace '+' with space, then decodeURIComponent. But that would be redundant. For example, if the string is "a+b", replacing '+' with space gives "a b", then decodeURIComponent would do nothing. But maybe the problem wants to ensure that '+' are replaced with spaces before decoding. Hmm. Maybe the problem is that the query string uses '+' as space, and the decodeURIComponent is applied after replacing '+' with space. So for example, if the key is "key+val", then replace '+' with space to get "key val", then decodeURIComponent (which would do nothing here). Or maybe the problem wants to first replace '+' with space, then decodeURIComponent. So the process is:

For each key and value:

1. Replace all '+' with spaces.
2. Then apply decodeURIComponent.

Wait, but decodeURIComponent already replaces '+' with space. So if you first replace '+' with space, then decodeURIComponent would do the same. So maybe the problem is that the key and value are first decoded with decodeURIComponent, which includes replacing '+' with space. So maybe the steps are: split the key and value, then decodeURIComponent, which will replace '+' with space.

But the problem says: "Both key and value are decoded with decode toURIComponent after replacing '+' with a space." So maybe the order is first replace '+' with space, then decodeURIComponent. So for example, if the value is "a+b", replacing '+' with space gives "a b", then decodeURIComponent would leave it as "a b".

But in reality, decodeURIComponent would do that anyway. So maybe the problem is just using the standard decodeURIComponent, which handles '+' as space. So perhaps the problem is just saying that the key and value are decoded with decodeURIComponent, which includes replacing '+' with space.

So for the function, the steps are:

1. Remove the leading '?' if present.
2. Split the query string by '&' into parts.
3. For each part, split into key and value on the first '='.
4. If there's no '=', the value is empty string.
5. Decode key and value by replacing '+' with space, then decodeURIComponent.
6. For duplicate keys, collect them into an array.

So, for example, if the query is "a=1&b=2", the result is {a: "1", b: "2"}.

If the query is "a=1&a=2", the result is {a: ["1", "2"]}.

Now, how to implement this in TypeScript.

First, process the input string. Remove the leading '?', if any.

So qs = qs.replace(/^&/,'')? Or qs = qs.replace(/^?/,'')?

Wait, the query string may start with '?', which should be ignored. So first, remove the '?' if present. So:

const query = qs.replace(/^$/, '');

Wait, the query string could be empty. For example, if the input is "?", then after removing the leading '?', it's empty. So split by '&' would be an empty array. So that's handled.

Then split the query into parts by '&' and filter out any empty parts.

So:

const parts = query.split('&').filter(part => part !== '');

Then for each part, split into key and value.

For each part, split on the first '='. So for a part like 'key=val', split into key and val. For a part like 'key', split into key and empty string.

In TypeScript, we can split on the first '=' by using split('=', 2). So:

for (const part of parts) {
    const [key, value] = part.split('=', 2);
    // process key and value
}

Then, decode key and value.

The problem says: key and value are decoded with decodeURIComponent after replacing '+' with space. So first replace '+' with space, then decodeURIComponent.

So for key and value:

function decode(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
}

So for each key and value, apply this function.

Once decoded, we need to add them to the result object. If the key already exists, append the value to an array. Otherwise, set the key with the value.

So, the result is a Record<string, string | string[]>. So, for each key, if it's already in the object, push the value to the array. Else, set it as a single value.

Implementing this with a loop.

Initialize an empty object (Record<string, string | string[]>).

Loop through each part:

for (const part of parts) {
    const [key, value] = part.split('=', 2);
    const decodedKey = decode(key);
    const decodedValue = decode(value);
    // process
}

Wait, but the value may be undefined if there's no '='. For example, if the part is 'key', then split into ['key', undefined]. So in that case, the value is empty string.

So in code:

const [key, value] = part.split('=', 2);
const decodedKey = decode(key);
const decodedValue = value !== undefined ? decode(value) : '';

Wait, no. If the part is split into two parts, then value is the second part. If the part is 'key', then split into ['key', undefined], so value is undefined. So in that case, the value is empty string.

So, for the value, if it's undefined, we use empty string. Else, decode it.

So:

const [keyPart, valuePart] = part.split('=', 2);
const key = keyPart;
const value = valuePart !== undefined ? valuePart : '';

Then decode key and value.

Wait, but the key and value are split on the first '='. So for a part like 'a=1=2', the split on '=' with 2 parts would be ['a', '1=2'], so the value is '1=2'.

So, the code for splitting is correct.

Now, the decode function:

function decode(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
}

But in TypeScript, we need to define this function inside the parseQuery function, or as a helper.

Now, putting it all together.

The parseQuery function:

export function parseQuery(qs: string): Record<string, string | string[]> {
    // process qs
    const query = qs.replace(/^?/,'');
    const parts = query.split('&').filter(p => p !== '');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        const [keyPart, valuePart] = part.split('=', 2);
        const key = keyPart;
        const value = valuePart !== undefined ? valuePart : '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        // process key and value
        if (result[key] === undefined) {
            result[key] = decodedValue;
        } else {
            if (Array.isArray(result[key])) {
                (result[key] as string[]).push(decodedValue);
            } else {
                result[key] = [result[key], decodedValue];
            }
        }
    }

    return result;
}

Wait, but the decode function is not defined. So inside the function, we can define a helper function.

But in TypeScript, functions can be nested. So inside parseQuery, define decode as a helper.

But in the code, the decode function is applied to key and value.

Wait, the code above for decodedKey and decodedValue is:

const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));

But the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So the code above is correct.

But the code for decodedKey and decodedValue is using decodeURIComponent on the string after replacing '+' with space.

So, for example, if the key is "key+val", replace '+' with space gives "key val", then decodeURIComponent would decode it as "key val".

But if the key is "key%20val", then replace '+' with space would leave it as "key%20val", then decodeURIComponent would decode it to "key val".

So the code is correct.

But in the code above, the key and value are processed as follows:

For the key, replace '+' with space, then decodeURIComponent.

Same for value.

So the code for decodedKey is:

decodeURIComponent(key.replace(/\+/g, ' ')).

Same for value.

So the code for the function is:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.replace(/^?/,'');
    const parts = query.split('&').filter(p => p !== '');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        const [keyPart, valuePart] = part.split('=', 2);
        const key = keyPart;
        const value = valuePart !== undefined ? value valuePart : '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            if (Array.isArray(result[decodedKey])) {
                (result[decodedKey] as string[]).push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }

    return result;
}

Wait, but in the code above, the keyPart and valuePart are split. Then, key is keyPart, value is valuePart or empty.

But in the code, the key is keyPart, and the value is valuePart or empty.

But then, the decodedKey and decodedValue are computed from key and value.

But in the code above, the key is keyPart, and the value is valuePart or empty.

But the code uses the keyPart and valuePart directly, not the decoded versions. Wait, no. The code uses keyPart and valuePart, then applies the decode steps.

Wait, the keyPart is the original key string (before decoding), and valuePart is the original value string.

So for example, if the part is "key+val=1", then keyPart is "key+val", valuePart is "1".

Then, decodedKey is decodeURIComponent("key+val".replace(/\+/g, ' ')) → decodeURIComponent("key val") → "key val".

Similarly for the value.

Yes.

Now, the code for the loop:

for each part in parts:

split into keyPart and valuePart.

Then, process keyPart and valuePart.

Now, the code for handling the result:

if the key is not in the result, set it to the decodedValue.

Else, if it's already an array, push the decodedValue.

Else, convert it to an array and push.

But in TypeScript, the result is a Record<string, string | string[]>, so the code is correct.

But in the code, the key is keyPart, which is the original key string, not the decoded key. Wait, no. The code uses keyPart as the key, but the key is decoded. Wait, no. The key is keyPart, which is the original key string. The decodedKey is the decoded key. Wait, the code uses decodedKey as the key in the result object.

Wait, no. The code is using the decodedKey as the key in the result object. Because the key is decoded.

Wait, the code has:

const decodedKey = decodeURIComponent(keyPart.replace(/\+/g, ' '));

Then, the key in the result is decodedKey.

So the key is decoded, not the original keyPart.

Yes. Because the problem says that both key and value are decoded.

So the code is correct.

But in the code above, the key is keyPart, and the value is valuePart.

But the code uses decodedKey and decodedValue.

Yes.

So the code is correct.

Now, testing some cases.

Case 1: qs is "a=1&b=2".

After removing '?', it's "a=1&b=2".

Split into parts ["a=1", "b=2"].

For each part:

First part: split into keyPart "a", valuePart "1".

decodedKey is "a", decodedValue is "1".

result becomes {a: "1"}.

Second part: keyPart "b", valuePart "2" → result becomes {a: "1", b: "2"}.

Case 2: qs is "a=1&a=2".

Split into ["a=1", "a=2"].

First part: key "a", value "1" → result {a: "1"}.

Second part: key "a", value "2" → result {a: ["1", "2"]}.

Case 3: qs is "a".

Split into ["a"].

split into keyPart "a", valuePart undefined → value is "".

decodedKey is "a", decodedValue is "".

result is {a: ""}.

Case 4: qs is "a+val=1".

split into ["a+val=1"].

split into keyPart "a+val", valuePart "1".

decodedKey is "a val", decodedValue is "1".

result is { "a val": "1" }.

Case 5: qs is "a%20val=1".

split into ["a%20val=1"].

split into keyPart "a%20val", valuePart "1".

keyPart is "a%20val" → replace '+' with space (there are none), then decodeURIComponent → "a val".

valuePart is "1" → decodedValue is "1".

So result is { "a val": "1" }.

Case 6: qs is "a=1+2".

split into ["a=1+2"].

split into keyPart "a", valuePart "1+2".

decodedKey is "a", decodedValue is "1 2".

So result is {a: "1 2"}.

So the code seems to handle all these cases.

Now, edge cases:

- Empty qs: qs is "" → after removing '?', it's empty. split into empty array. result is empty object.

- qs is "?a=1" → after removing '?', it's "a=1" → parsed as {a: "1"}.

- qs is "&a=1" → split into ["a=1"] → parsed as {a: "1"}.

- qs is "a=1&" → split into ["a=1"] → parsed as {a: "1"}.

So the code is correct.

Now, implement this in TypeScript.

But in the code above, in the loop, the code uses keyPart and valuePart, then processes them.

Now, the code for the loop:

for (const part of parts) {
    const [keyPart, valuePart] = part.split('=', 2);
    const key = keyPart;
    const value = valuePart !== undefined ? valuePart : '';
    const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
    ...
}

But in the code, the key is keyPart, and the value is valuePart or empty.

Then, decodedKey and decodedValue are computed.

Now, the code uses the decodedKey and decodedValue as the key and value in the result.

Yes.

Now, the code for the result is:

if (result[decodedKey] === undefined) {
    result[decodedKey] = decodedValue;
} else {
    if (Array.isArray(result[decodedKey])) {
        (result[decodedKey] as string[]).push(decodedValue);
    } else {
        result[decodedKey] = [result[decodedKey], decodedValue];
    }
}

This handles the case where the key exists once, and then multiple times.

Now, the code is correct.

Now, the function is exported as parseQuery.

Now, the code should be written as a TypeScript module, which exports the function.

Now, the code should be written as a single code block, with the function.

So the final code:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.replace(/^?/,'');
    const parts = query.split('&').filter(p => p !== '');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        const [keyPart, valuePart] = part.split('=', 2);
        const key = keyPart;
        const value = valuePart !== undefined ? valuePart : '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            if (Array.isArray(result[decodedKey])) {
                (result[decodedKey] as string[]).push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }

    return result;
}

Wait, but the code uses decodeURIComponent on the key and value after replacing '+' with space. So the code is correct.

Yes.

Now, test the code.

Another case: qs is "a=+b".

Split into ["a=+b"].

split into keyPart "a", valuePart "+b".

decodedKey is "a", decodedValue is decodeURIComponent("+b".replace(/\+/g, ' ')) → decodeURIComponent(" b") → " b".

So the value is " b".

Yes.

Another case: qs is "a%20b=1%202".

split into ["a%20b=1%202"].

split into keyPart "a%20b", valuePart "1%202".

decodedKey is decodeURIComponent("a%20b".replace(/\+/g, ' ')) → decodeURIComponent("a b") → "a b".

decodedValue is decodeURIComponent("1%202".replace(/\+/g, ' ')) → decodeURIComponent("1 2") → "1 2".

So result is { "a b": "1 2" }.

Yes.

Now, the code should be correct.

Now, write the code as a TypeScript module, with the function exported.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.replace(/^?/,'');
    const parts = query.split('&').filter(p => p !== '');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        const [keyPart, valuePart] = part.split('=', 2);
        const key = keyPart;
        const value = valuePart !== undefined ? valuePart : '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
        } else {
            if (Array.isArray(result[decodedKey])) {
                (result[decodedKey] as string[]).push(decodedValue);
            } else {
                result[decodedKey] = [result[decodedKey], decodedValue];
            }
        }
    }

    return result;
}
```