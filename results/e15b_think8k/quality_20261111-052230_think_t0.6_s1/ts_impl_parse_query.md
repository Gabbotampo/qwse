<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the function should ignore any leading '?'. So I'll start by checking if the input starts with '?', and if so, remove it. Then split the query string by '&' to get each key-value pair.

For each pair, I need to split into key and value by the first '='. So for a pair like "key=value", split on '='. But if there's no '=', the key gets the value as an empty string. Also, if there's a key without a value, like "key", then the value is "".

Once I have the key and value, I need to decode them using decodeURIComponent, replacing '+' with space. Wait, the problem says to decode after replacing '+' with space. So first replace '+' with ' ', then decodeURIComponent?

Wait, the description says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the steps are: for each part, replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+val", it becomes "key val" after replacing '+', then decodeURIComponent (though in this case, it's already decoded).

So for each key and value, process them as follows:

key = pair.split('=')[0], value = pair.split('=')[1] || ''

Then process key and value by replacing '+' with ' ', then decodeURIComponent.

Wait, but the split on '=' might have multiple parts. For example, "key=val+ue" would split into key and val+ue. Then, for the value part, replace '+' with space, then decodeURIComponent.

So, for each pair:

split into key and value parts. The value is the part after the first '='. If there's no '=', then value is empty string.

Once key and value are extracted, process them by replacing '+' with ' ', then decodeURIComponent.

Then, the key is added to the result object. If the key already exists, append the value to an array. Otherwise, set it as a string.

So, steps:

1. Remove leading '?' from qs.

2. Split the remaining string by '&' to get each pair.

3. For each pair:

   a. Split into key and value by first '='.

   b. Process key and value by replacing '+' with ' ' and decodeURIComponent.

   c. Add to the result object.

Now, handling empty pairs. The problem says empty pairs are skipped. So if a pair is empty (like after splitting by '&', if the pair is an empty string), we skip it.

So, for example, if the query is "a&", then the pair is empty, so skip.

So, in code:

First, process the qs:

const query = qs.startsWith('?') ? qs.slice(1) : qs;

Then split into pairs: const pairs = query.split('&').filter(pair => pair.length > 0);

Then for each pair in pairs:

split into key and value.

For splitting, split on '=' once. So for a pair, split into parts = pair.split('=', 2). So parts[0] is key, parts[1] is value. If parts has length 1, then value is empty.

Then process key and value:

const key = decodeURIComponent(parts[0].replace(/\+/g, ' '));
const value = parts[1] ? decodeURIComponent(parts[1].replace(/\+/g, ' ')) : '';

Then add to the result.

Now, for the result object: if the key is already present, append the value to an array. Otherwise, set it as a string.

So, in TypeScript:

function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    
    for (const pair of pairs) {
        const [keyPart, valuePart] = pair.split('=', 2);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = valuePart 
            ? decodeURIComponent(valuePart.replace(/\+/g, ' '))
            : '';
        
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

Wait, but in TypeScript, the initial result is a Record, which is a map of strings to string or string array. So, when a key is first encountered, it's set as a string. Then, when it's encountered again, we need to convert it to an array and push.

Yes, that seems correct.

Testing some cases:

Case 1: "a=1&b=2" → {a: '1', b: '2'}

Case 2: "a=1&a=2" → {a: ['1', '2']}

Case 3: "a" → {a: ''}

Case 4: "a=+b" → key is 'a', value is ' b' (after replacing '+' with space and decoding).

Another case: "a=1+2&b=3" → key a is '1 2', b is '3'.

Edge case: empty query string → returns empty object.

Also, leading and trailing & are handled by split and filter.

Yes, the code should handle that.

So the function is written as above. Now, the code needs to be in a TypeScript module, exporting the function. The user says to use only plain TypeScript, no imports, enums, namespaces.

So the code would be:

export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    
    for (const pair of pairs) {
        const [keyPart, valuePart] = pair.split('=', 2);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = valuePart 
            ? decodeURIComponent(valuePart.replace(/\+/g, ' '))
            : '';
        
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

Yes, that should work. The code is enclosed in a single fenced code block.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    
    for (const pair of pairs) {
        const [keyPart, valuePart] = pair.split('=', 2);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = valuePart 
            ? decodeURIComponent(valuePart.replace(/\+/g, ' '))
            : '';
        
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