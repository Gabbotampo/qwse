<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the function should ignore any leading '?'. So I'll start by checking if the input starts with a '?'. If it does, I'll slice it off. But wait, the query string could be empty after that, like if the input is just '?', so I need to handle that case.

Next, the query string is split by '&' into pairs. Each pair is a key-value pair. But there might be empty pairs, which should be skipped. So I'll split the string by '&' and filter out any empty strings.

For each pair, I need to split into key and value. The first '=' separates them. If there's no '=', then the value is an empty string. So for each pair, split on the first '='. For example, "key=value" becomes key and value. If it's "key", then key is the key and value is empty.

Then, both key and value need to be decoded. The decoding process is to replace '+' with space first, then use decodeURIComponent. Wait, the problem says to replace '+' with space first, then decode. So maybe I should first replace all '+' with spaces in the key and value, then decode.

Wait, the problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the steps are: replace '+' with space in the key and value, then apply decodeURIComponent. Wait, or is it that the key and value are first decoded by replacing '+' with space, then decodeURIComponent? Or is the replacement done before decoding?

Let me re-read the problem statement: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the order is: first replace '+' with space, then apply decodeURIComponent. So for example, if the key is "hello+world", after replacing '+' with space, it becomes "hello world", then decodeURIComponent is applied. Wait, but decodeURIComponent would decode any other percent-encoded characters. So the process is: take the key and value, replace all '+' with space, then decodeURIComponent.

So for each key and value, first replace '+' with space, then decodeURIComponent.

So for each pair, split into key and value parts. Then process each part.

Now, the function should collect all key-value pairs. If a key appears multiple times, it should be an array of values in order.

So, I'll create an object (a Record) where each key maps to an array of values. For each pair, split into key and value, process them, and add to the object.

Let me outline the steps:

1. Remove leading '?' if present.
2. Split the string by '&' to get each pair.
3. For each pair:
   a. Split into key and value by the first '='.
   b. If there's no '=', value is empty string.
   c. Process key and value by replacing '+' with space, then decodeURIComponent.
4. For each key, add the value to the object. If the key already exists, push to the array.

Wait, but how to split on the first '='? For example, if the pair is "key=value1=value2", the split should be key and value1=value2. So splitting on the first '='.

In JavaScript, splitting with split('=', 1) would split into two parts. Wait, split with a limit. For example, "a=b=c".split('=', 1) would give ["a", "b=c"].

So for each pair, split into key and value parts using split('=', 1). Then, the key is the first part, and the value is the second part (if exists).

So, for each pair in the split by '&':

- Split into key and value parts using split('=', 1)
- If there's no '=', then value is empty string.
- Then, process key and value by replacing '+' with space, then decodeURIComponent.

Wait, but the value part may have '=' in it. For example, a value could be "value=with=equal". But according to the problem, the key and value are split by the first '='. So the rest of the string after the first '=' is considered the value.

So, the splitting is done on the first '='.

Once the key and value are extracted, process them.

So, for example, if the pair is "key=val", then key is "key", value is "val".

Now, for processing:

Take the key string, replace all '+' with space, then decodeURIComponent.

Same for the value.

Once processed, add to the object.

Now, the function should return a Record<string, string | string[]>.

So, for each key, if it's already present, we push the value into the array. If not, we create a new array with the value.

So, let's code this.

First, handle the leading '?'. So:

const query = qs.startsWith('?') ? qs.slice(1) : qs;

Then, split into pairs by splitting on '&' and filtering out empty strings.

const pairs = query.split('&').filter(pair => pair.length > 0);

Then, create an object (result: Record<string, string | string[]>).

Initialize as an empty object.

Then for each pair in pairs:

Split into key and value parts.

const [keyPart, valuePart] = pair.split('=', 1);

Wait, split with split('=', 1) gives an array of two elements. So if the pair is "key=value", split into ["key", "value"].

But if the pair is "key", split into ["key", undefined]. So, then the valuePart is undefined. So, in that case, the value is an empty string.

So, for each pair:

const [keyStr, valueStr] = pair.split('=', 1);

let value = valueStr !== undefined ? valueStr : '';

Then, process keyStr and valueStr.

Wait, but the original pair is split into keyStr and valueStr. So, keyStr is the key part, and valueStr is the value part. So, for example, if the pair is "key=val", then keyStr is "key", valueStr is "val".

Then, process keyStr and valueStr.

But the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space.

So for keyStr:

const decodedKey = decodeURIComponent(keyStr.replace(/\+/g, ' '));

Same for valueStr:

const decodedValue = decodeURIComponent(valueStr.replace(/\+/g, ' '));

Wait, but the valueStr could be undefined. So, if valueStr is undefined, then the value is an empty string. So, for example, if the pair is "key", then valueStr is undefined, so value is "".

So, for each pair, process keyStr and valueStr as follows:

const key = keyStr.replace(/\+/g, ' ').replace(/%20/g, ' '); Wait, no. Wait, the problem says to replace '+' with space first, then decodeURIComponent. So the steps are: first replace all '+' with spaces, then decodeURIComponent.

So, for keyStr, first replace '+' with space, then decodeURIComponent.

Same for valueStr.

So:

const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
const value = decodeURIComponent(value to process).

Wait, but valueStr could be undefined. So:

if (valueStr === undefined) {
   value = '';
} else {
   value = decodeURIComponent(valueStr.replace(/\+/g, ' '));
}

Wait, but the valueStr could be the empty string. For example, if the pair is "key=". Then the valueStr is "", so after replacing '+' with space, it's still "", then decodeURIComponent would leave it as "".

But according to the problem statement, empty pairs are skipped. Wait, no. The problem says that empty pairs are skipped. Wait, the problem says: "pairs are separated by '&', empty pairs are skipped."

So, when splitting by '&', we filter out empty strings. So for example, if the query string is "a&", then splitting by '&' gives ["a", ""], and filtering out empty strings gives ["a"].

So, the pairs array only contains non-empty strings.

But for each pair, even if it's like "key=", the split into keyStr and valueStr would be keyStr is "key", valueStr is "".

So, in that case, the value is "".

So, for each pair, after splitting into keyStr and valueStr, process them as follows:

keyStr is the key part, valueStr is the value part (could be empty string).

So, process keyStr and valueStr.

So, code steps:

for each pair in pairs:

   split into keyStr and valueStr (split on first '=')

   process keyStr: replace '+' with space, then decodeURIComponent.

   process valueStr: same, but if valueStr is undefined, then value is "".

Wait, but valueStr is the second part of the split. So, for example, if the pair is "key", then split into ["key", undefined], so valueStr is undefined. So the value is "".

So, for the value:

let value = valueStr !== undefined ? valueStr : '';

Then, process the value: replace '+' with space, then decodeURIComponent.

So:

const processedValue = value.replace(/\+/g, ' ').replace(/%20/g, ' ') ? Wait, no. Wait, the problem says that the key and value are decoded with decodeURIComponent after replacing '+' with space. So the steps are: replace '+' with space, then decodeURIComponent.

So, for example, if the valueStr is "hello+world", after replacing '+' with space, it's "hello world", then decodeURIComponent is applied. But if there are other percent-encoded characters, like "%20", they are decoded as well.

So, for the value:

const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));

Same for the key.

So, for the key:

const processedKey = decodeURIComponent(keyStr.replace(/\+/g, ' '));

So, the code for processing key and value.

Once processed, we need to add to the result object.

So, for each key, if it's already present, push the value into the array. Otherwise, create a new array with the value.

So, in TypeScript, the result is an object where each key maps to either a string or an array of strings.

So, initializing as an empty object.

Then, for each processed key and value:

if (result[processedKey] is undefined) {
   result[processedKey] = [processedValue];
} else {
   (result[processedKey] as string[]).push(processedValue);
}

But in TypeScript, we can use a loop.

So, in code:

const result: Record<string, string | string[]> = {};

for (const pair of pairs) {
   const [keyStr, valueStr] = pair.split('=', 1);
   let value = valueStr !== undefined ? valueStr : '';
   const processedKey = decodeURIComponent(keyStr.replace(/\+/g, ' '));
   const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
   if (result[processedKey] === undefined) {
      result[processedKey] = [processedValue];
   } else {
      const existing = result[processedKey] as string[];
      existing.push(processedValue);
   }
}

Wait, but the valueStr could be empty. For example, if the pair is "key=", then valueStr is "".

So, the code for processing the value is:

valueStr is the value part (could be empty string). Then, replace '+' with space, then decodeURIComponent.

So, for example, if valueStr is "", then processedValue is decodeURIComponent("") which is "".

So, that's correct.

Now, let's test some examples.

Example 1:

Input: "a=1&b=2"

Split into ["a=1", "b=2"]

Each pair:

First pair: split into "a" and "1". Process key: "a", value: "1".

So, result is {a: ["1"], b: ["2"]}.

Another example: "a+1=2&b=3"

Split into ["a+1=2", "b=3"]

First pair: keyStr is "a+1=2", split into keyStr is "a+1=2" (split on first '='?), no. Wait, split on first '='. So for the pair "a+1=2", split into ["a+1", "2"], because the first '=' is at the third character.

So keyStr is "a+1", valueStr is "2".

Processing keyStr: replace '+' with space: "a 1", then decodeURIComponent: "a 1".

Processing valueStr: "2" → decodeURIComponent is "2".

So the key is "a 1", value is "2".

Another example: "key=val+ue".

Split into ["key=val+ue"].

Split into keyStr "key" and valueStr "val+ue".

Process key: "key".

Process value: "val+ue" → replace '+' with space → "val ue" → decodeURIComponent → "val ue".

So the value is "val ue".

Another example: "key" → split into keyStr "key", valueStr undefined → value is "".

So processed key is "key", value is "".

Another case: "a+ =b+ c" → split into keyStr "a+ " and valueStr "b+ c".

Processing keyStr: replace '+' with space → "a  ", then decodeURIComponent → "a  ".

Processing valueStr: replace '+' with space → "b  c", decodeURIComponent → "b  c".

So, the key is "a  ", value is "b  c".

Now, what about if a key appears multiple times?

For example, "a=1&a=2".

Split into ["a=1", "a=2"].

First pair: keyStr "a", valueStr "1" → processed key "a", value "1".

Second pair: same key, so push "2" into the array. So result is {a: ["1", "2"]}.

Now, code seems correct.

Now, let's code this in TypeScript.

But the function is called parseQuery, and it's exported.

So, the code would be:

export function parseQuery(qs: string): Record<string, string | string[]> {
   const query = qs.startsWith('?') ? qs.slice(1) : qs;
   const pairs = query.split('&').filter(pair => pair.length > 0);
   const result: Record<string, string | string[]> = {};
   for (const pair of pairs) {
      const [keyStr, valueStr] = pair.split('=', 1);
      let value = valueStr !== undefined ? valueStr : '';
      const processedKey = decodeURIComponent(keyStr.replace(/\+/g, ' '));
      const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
      if (result[processedKey] === undefined) {
         result[processedKey] = [processedValue];
      } else {
         const existing = result[processedKey] as string[];
         existing.push(processedValue);
      }
   }
   return result;
}

Wait, but in the case where the valueStr is undefined, we set value to empty string. Then, process that value.

But the code for processing value is:

value is valueStr or empty string, then replace '+' with space, then decodeURIComponent.

Yes.

Testing edge cases:

Case 1: qs is empty string. Then query is empty, pairs is empty array. So result is empty object.

Case 2: qs is "?a=b", then query is "a=b", split into ["a=b"], processed into key "a", value "b".

Case 3: qs is "a=+b", then keyStr is "a", valueStr is "+b".

Processing key: "a" → decoded as "a".

Processing value: "+b" → replace '+' with space → " b", then decodeURIComponent → " b".

So, value is " b".

Another case: "a=+b&c=+d" → keys "a" and "c", values " b" and " d".

Another case: "a=1&b=2&a=3" → key "a" has array ["1", "3"].

This seems to handle all cases.

Now, check if the code uses only plain TypeScript. The code uses split, filter, map, etc., and decodeURIComponent, which is a built-in function. No imports, no enums, no namespaces. So that's correct.

So the code should be as written.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};
    for (const pair of pairs) {
        const [keyStr, valueStr] = pair.split('=', 1);
        let value = valueStr !== undefined ? valueStr : '';
        const processedKey = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[processedKey] === undefined) {
            result[processedKey] = [processedValue];
        } else {
            const existing = result[processedKey] as string[];
            existing.push(processedValue);
        }
    }
    return result;
}
```