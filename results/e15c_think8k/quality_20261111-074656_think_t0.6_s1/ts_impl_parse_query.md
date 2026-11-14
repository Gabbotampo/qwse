<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the input is a query string. The function should ignore any leading '?', so I'll start by checking if the string starts with that. If it does, I'll slice it off. Then, I need to split the remaining string by '&' to get each key-value pair.

But wait, empty pairs should be skipped. So after splitting, I should filter out any empty strings. For each pair, I need to split into key and value by the first '='. So, for each pair, split on the first '='. The part before is the key, the part after is the value. If there's no '=', then the value is an empty string.

Then, both key and value need to be decoded with decodeURIComponent, but replacing '+' with space. Wait, the problem says to decode after replacing '+' with space. So maybe first replace '+' with space, then decodeURIComponent? Or is it the other way around? Let me check the problem statement again.

The problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the process is: take the key and value, replace '+' with space, then decodeURIComponent. Or maybe the order is that the key and value are first decoded by replacing '+' with space, then decodeURIComponent? Or maybe the decoding is done by first replacing '+' with space, then using decodeURIComponent?

Hmm, the wording is a bit ambiguous. Let me think. The problem says "decoded with decodeURIComponent after replacing '+' with a space". So perhaps the steps are: take the original key and value, first replace all '+' with spaces, then apply decodeURIComponent. So for example, if the key is "key+val", it becomes "key val" after replacing '+', then decodeURIComponent would do nothing if there are no other encoded characters. Wait, but maybe the original key is "key%2Bval", which would decode to "key+val", then replace '+' with space to get "key val".

So the steps for each key and value would be: take the string, replace '+' with ' ', then decodeURIComponent. So for the key and value parts, first replace '+' with space, then decodeURIComponent.

So for each pair, split into key and value parts. Then process each part.

So for example, if the pair is "key=val", then key is "key", value is "val". Both are processed as described.

Now, the function needs to collect all key-value pairs, and if a key appears multiple times, it should be an array. So, I'll need to use a Map or an object where each key maps to an array. For each key, push the value into the array.

So the steps:

1. Remove leading '?' if present.
2. Split the string by '&' to get each pair.
3. For each pair, trim whitespace (though the problem says empty pairs are skipped, so maybe trim is not needed, but perhaps the pair could be empty if there's something like "&").
4. For each pair, split into key and value by first '='. If there's no '=', then value is empty.
5. Process key and value by replacing '+' with space, then decodeURIComponent.
6. Add to the result object: if the key exists, push the value into the array; else, set the key to the value.

Now, how to split the pair into key and value. For example, for a pair like "key=val", split on the first '='. So split on '=' once. So using split('=', 2) would give an array of two elements. If the pair is "key", then split would give ["key", ""], so the value is empty.

So for each pair:

const parts = pair.split('=', 2);
const key = parts[0];
const value = parts[1] || '';

Then process key and value.

Processing: replace '+' with space, then decodeURIComponent.

So for key, replace all '+' with ' ', then decodeURIComponent. Same for value.

So for example, if the key is "hello+world", after replacing '+' with space, it becomes "hello world", then decodeURIComponent would do nothing if there are no other encoded chars.

Wait, but the problem says "decoded with decodeURIComponent after replacing '+' with a space". So the order is first replace '+' with space, then decodeURIComponent. So the key is processed as:

const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));

Same for the value.

Once the key and value are processed, then add them to the result.

Now, how to handle multiple occurrences of the same key. So, for each key, we can have an array. So, in the result object, if the key exists, push the value into the array. Otherwise, set it as a single-element array.

So, in TypeScript, the return type is Record<string, string | string[]>. So for each key, if it's encountered multiple times, it's an array. Otherwise, it's a string.

So, the code structure would be:

function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    // process qs
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const [key, value] = pair.split('=', 2);
        const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = processedValue;
        } else {
            if (Array.isArray(result[processedKey])) {
                result[processedKey].push(processedValue);
            } else {
                result[processedKey] = [result[processedKey], processedValue];
            }
        }
    }
    return result;
}

Wait, but in the case where the key is not present, we set it to the value. If it is present, we check if it's an array. If not, convert it to an array and push. Otherwise, push the new value.

But in TypeScript, the initial value is a string, so when we first assign, it's a string. Then, when it's encountered again, we convert it to an array.

But the code above would work. However, in the case where the key is already an array, we push. Otherwise, we create a new array with the existing value and the new value.

Wait, but in the first case, when the key is not present, we set it to the processedValue. So, for example, if the first occurrence is "key=val", then result[processedKey] is "val". Then, if another pair "key=val2" comes, we check if result[processedKey] is an array. It's not, so we create a new array with [result[processedKey], processedValue], which would be ["val", "val2"]. Then, next time, if another "key=val3" comes, we check if it's an array, which it is, and push.

Yes, that should work.

Wait, but in the code above, when we check if result[processedKey] is undefined, we set it to processedValue. Otherwise, we check if it's an array. But what if the existing value is a string? Then we need to convert it into an array and push the new value.

But in the code, the else block checks if it's an array. If not, then it's a string, so we create a new array with the existing value and the new value. So that's correct.

So the code would handle that.

But let's test some cases.

Case 1: "a=1&b=2" → result is {a: "1", b: "2"}.

Case 2: "a=1&a=2" → {a: ["1", "2"]}.

Case 3: "a" → {a: ""}.

Case 4: "a+1=2" → key is "a 1", value is "2".

Case 5: "a=+b" → key is "a", value is " b" (since the original value is "+b", replace '+' with space → " b", then decodeURIComponent (which would do nothing, so " b").

But wait, the code replaces '+' in the key and value. So for the key part, it's key.replace(/\+/g, ' ') and then decodeURIComponent. Same for value.

So, for example, if the key is "key+val", then after replacing '+' with space, it becomes "key val", then decodeURIComponent would do nothing. So the processedKey is "key val".

Another example: if the value is "hello+world", then after replacement it's "hello world", then decodeURIComponent would do nothing. So the value is "hello world".

But if the value is "hello%2Bworld", then after replacing '+' with space, it becomes "hello%2Bworld", then decodeURIComponent would turn it into "hello+Bworld". Wait, no. Wait, the original value is "hello%2Bworld". So when we do replace '+' with space, it becomes "hello%2Bworld" (since the '+' is not present in the original value). Wait, no. Wait, the value is "hello%2Bworld". So the '+' is in the value. So, for example, if the value is "hello+world", then replacing '+' with space would be "hello world". But if the value is "hello%2Bworld", then the '+' is part of the encoded string. So, in that case, the code would first replace '+' with space, then decodeURIComponent.

Wait, maybe I should think of the process as:

For the key and value parts, first replace '+' with space, then decodeURIComponent.

So for example, the key is "key+val", which becomes "key val" after replacing '+' with space, then decodeURIComponent would do nothing. So processedKey is "key val".

But if the key is "key%2Bval", then after replacing '+' with space, it's "key%2Bval", then decodeURIComponent would turn it into "key+Bval".

Wait, but the key is "key%2Bval" → after replacing '+' with space, it's "key%2Bval" (since the '+' is not present in the original key). Wait, no. Wait, the key is "key%2Bval". The '+' is part of the encoded string. So in the original key, there is no '+' character. So the key is "key%2Bval" → when you replace '+' with space, it's still "key%2Bval", then decodeURIComponent would turn it into "key+Bval".

But if the key was "key+val", then replacing '+' with space would make "key val", then decodeURIComponent would do nothing. So that's correct.

So the code is correct.

Another test case: empty query string. For example, qs is "", then query is "", split into empty array. So no pairs. The result is an empty object.

Another case: qs is "?a=1", then query is "a=1", split into ["a=1"], processed to {a: "1"}.

Another case: qs is "?a=1&b=2", then result is {a: "1", b: "2"}.

What about a key with multiple values? Like "a=1&a=2" → {a: ["1", "2"]}.

Now, what about if a key is present once, and then again. The code handles that.

Now, what about a key with no value, like "a". Then, the value is "".

So in the code, for the pair "a", split into ["a", ""], then process key and value.

So processedKey is decodeURIComponent("a".replace(/\+/g, ' ')) → "a".

processedValue is decodeURIComponent("" → replace '+' with space, which is "" → decodeURIComponent gives "".

So the value is "".

So the code would set the key to "".

Another case: "a=+b", which would split into key "a", value "+b".

Processing value: replace '+' with space → " b", then decodeURIComponent (which does nothing), so value is " b".

So the code would have key "a" with value " b".

So the code seems correct.

Now, implement this in TypeScript.

But in the code, the function is written as:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const [key, value] = pair.split('=', 2);
        const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = processedValue;
        } else {
            if (Array.isArray(result[processedKey])) {
                result[processedKey].push(processedValue);
            } else {
                result[processedKey] = [result[processedKey], processedValue];
            }
        }
    }
    return result;
}

But in TypeScript, when you assign to result[processedKey], which is of type string | string[], you need to make sure that the code is correct.

Wait, when you check if result[processedKey] is undefined, you assign processedValue, which is a string. Then, when it's not undefined, you check if it's an array. If not, you create a new array with the existing value and the new value. That's correct.

But in the else block, if the existing value is a string, then you convert it into an array and push the new value.

Yes.

So this code should work.

Now, test the code.

Another thing: the code uses the split('=', 2) which splits into two parts. For example, if the pair is "a=1=2", then split on '=' once, so key is "a", value is "1=2". Which is correct, because the first '=' is the separator.

So the code handles that.

So this should be the correct implementation.

Now, write the code as a TypeScript module, exporting the function.

The code should be in a single fenced code block, with exactly one code block.

So the code is:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const [key, value] = pair.split('=', 2);
        const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = processedValue;
        } else {
            if (Array.isArray(result[processedKey])) {
                result[processedKey].push(processedValue);
            } else {
                result[processedKey] = [result[processedKey], processedValue];
            }
        }
    }
    return result;
}

Yes, that's the code. Now check for any possible issues.

For example, if the key or value is empty. For example, pair is "a=". Then split into key "a", value "".

Processing value: replace '+' with space, then decodeURIComponent. So value is "".

So the code would set the key to "".

Another case: pair is "=". Then split into key "" and value "".

So processedKey is decodeURIComponent("" replace '+' with space → "" → decodeURIComponent → "".

processedValue is same as above. So the key is "" and value is "".

So the code would add that to the result.

So the code handles all cases.

Therefore, this should be the correct answer.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const [key, value] = pair.split('=', 2);
        const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = processedValue;
        } else {
            if (Array.isArray(result[processedKey])) {
                result[processedKey].push(processedValue);
            } else {
                result[processedKey] = [result[processedKey], processedValue];
            }
        }
    }
    return result;
}
```