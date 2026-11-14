<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either string or string[]. The requirements are a bit specific, so I should go through them one by one.

First, the function should ignore an optional leading '?'. So if the input starts with '?', we should process the rest. So I'll start by checking if the qs starts with '?', and if so, slice it off. But I need to handle cases where the qs is empty, like if it's just '?'.

Next, pairs are separated by '&'. So I'll split the string by '&' to get each key-value pair. But empty pairs should be skipped. So for each part in the split, if it's empty, we skip it.

Then, each pair is key and value separated by the first '='. So for each pair, split on the first '='. The part before is the key, the part after is the value. If there's no '=', then the value is an empty string.

After that, both key and value need to be decoded with decodeURIComponent, replacing '+' with space. Wait, the problem says "decoded with decodeURIComponent after replacing '+' with a space". So first, replace '+' with space in the key and value, then decodeURIComponent? Or is it that the decodeURIComponent is applied after replacing '+' with space? Let me check the description again.

"A key without '=' gets the value "". Both key and value are decoded with decodeURIComponent after replacing '+' with a space."

Ah, so the process is: for the key and value, first replace '+' with space, then decodeURIComponent. Or is it that the decodeURIComponent is applied to the string after replacing '+' with space? For example, if the value is "a+b", it becomes "a b" after replacing '+' with space, then decodeURIComponent is applied? Wait, no. The decodeURIComponent is applied after replacing '+' with space. So the steps are: take the key and value, replace '+' with space, then decodeURIComponent.

Wait, the wording is a bit ambiguous. Let me think. The problem says "decoded with decodeURIComponent after replacing '+' with a space". So first, replace '+' with space, then decodeURIComponent. So for example, if the value is "a%2Bb", replacing '+' with space would give "a b", then decodeURIComponent would decode %2B to B, resulting in "a b". But if the value is "a+b", replacing '+' with space gives "a b", and decodeURIComponent would leave it as "a b".

So for each key and value, first replace '+' with space, then apply decodeURIComponent.

So for the key and value parts, we process them as follows:

keyPart = keyStr.replace(/\+/g, ' ')
key = decodeURIComponent(keyPart)

valuePart = valueStr.replace(/\+/g, ' ')
value = decodeURIComponent(valuePart)

Wait, but the key and value are parts of the pair. So for a pair like "key=val", split on first '=', then key is "key", value is "val".

So, for each pair, split into key and value parts. Then process each part as described.

Now, handling the case where the key has no '='. For example, "key" would have key as "key", value as "".

Once we have the key and value, we need to add them to the result object. If the key already exists, we need to push the value into an array. Otherwise, set it as a string.

So, the steps:

1. Remove leading '?' from qs if present.

2. Split the remaining string by '&' to get each pair.

3. For each pair:

   a. Split into key and value by first '='.

   b. Process key and value by replacing '+' with space, then decodeURIComponent.

   c. If the key is present in the result, append the value to the array. Else, set as a string or array.

Now, code structure:

Function parseQuery(qs: string): Record<string, string | string[]> {

   let result: Record<string, string | string[]> = {};

   // process qs

   let query = qs.startsWith('?') ? qs.slice(1) : qs;

   if (query === '') return result;

   const pairs = query.split('&');

   for (const pair of pairs) {

      if (pair === '') continue;

      const [keyStr, valueStr] = pair.split('=', 2);

      // process keyStr and valueStr

      let key = keyStr.replace(/\+/g, ' ').decodeURIComponent();

      let value = valueStr ? valueStr.replace(/\+/g, ' ').decodeURIComponent() : '';

      // add to result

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

Wait, but in TypeScript, the decodeURIComponent is a function, so we need to call it. So for key:

key = decodeURIComponent(keyStr.replace(/\+/g, ' '));

Similarly for value.

So code:

function parseQuery(qs: string): Record<string, string | string[]> {

   const result: Record<string, string | string[]> = {};

   let query = qs.startsWith('?') ? qs.slice(1) : qs;

   if (query === '') return result;

   const pairs = query.split('&');

   for (const pair of pairs) {

      if (pair === '') continue;

      const [keyStr, valueStr] = pair.split('=', 2);

      // process key

      const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));

      // process value

      const value = valueStr === undefined ? '' : decodeURIComponent(valueStr.replace(/\+/g, ' '));

      // add to result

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

Wait, but in the case where the valueStr is undefined (when there's no '='), then value is an empty string.

Yes.

Testing some cases.

Test case 1: qs is "a=1&b=2", should return {a: "1", b: "2"}.

Test case 2: qs is "a=1&b=2&b=3", should return {a: "1", b: ["2", "3"]}.

Test case 3: qs is "a", should return {a: ""}.

Test case 4: qs is "a+b=c+d", after processing, key is "a b", value is "c d".

Another test case: qs is "?a=1", which becomes "a=1", parsed as {a: "1"}.

What about empty qs? Like qs is "", returns empty object.

What about qs is "?", which becomes empty string, returns empty object.

Edge cases handled.

Now, the code uses decodeURIComponent on the processed key and value.

Now, in TypeScript, the function is exported as a module. So the code should be:

export function parseQuery(qs: string): Record<string, string | string[]> {

   const result: Record<string, string | string[]> = {};

   let query = qs.startsWith('?') ? qs.slice(1) : qs;

   if (query === '') return result;

   const pairs = query.split('&');

   for (const pair of pairs) {

      if (pair === '') continue;

      const [keyStr, valueStr] = pair.split('=', 2);

      const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));

      const value = valueStr === undefined ? '' : decodeURIComponent(valueStr.replace(/\+/g, ' '));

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

Yes, this should work.

Now, check if the code uses only plain TypeScript, no imports, enums, namespaces. The code uses decodeURIComponent, which is a built-in function, so no problem. The function is exported, and the code is in a module.

So the final code is as above.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    let query = qs.startsWith('?') ? qs.slice(1) : qs;
    if (query === '') return result;
    const pairs = query.split('&');
    for (const pair of pairs) {
        if (pair === '') continue;
        const [keyStr, valueStr] = pair.split('=', 2);
        const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const value = valueStr === undefined ? '' : decodeURIComponent(valueStr.replace(/\+/g, ' '));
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