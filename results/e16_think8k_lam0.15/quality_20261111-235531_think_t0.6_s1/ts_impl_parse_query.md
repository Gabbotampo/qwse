<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the query string might start with a '?', which I should ignore. So I'll check if the first character is '?' and slice it off if so. Then, split the remaining string by '&' to get each key-value pair. But I need to skip any empty pairs, like if there's an '&' at the start or end.

For each pair, split it into key and value by the first '='. If there's no '=', then the value is an empty string. Then, I have to decode both key and value. The decoding process involves replacing '+' with spaces first, then using decodeURIComponent. Wait, the problem says to replace '+' with space before decoding? Or is it part of the decoding? Let me check the problem statement again.

Ah, it says: Both key and value are decoded with decodeURIComponent after replacing '+' with a space. So the steps are: replace '+' with space in the key and value, then decodeURIComponent. So for example, if the key is "a+b", after replacing '+' becomes "a b", then decodeURIComponent would turn that into "a b".

So for each part, I'll process them. Let me think about splitting the pair into key and value. For example, if the pair is "key=value", split into key and value. But if it's "key", then value is empty. If it's "key=val+ue", then after replacing '+' with space, it becomes "val ue", then decodeURIComponent.

Now, handling multiple occurrences of the same key. If a key appears more than once, it should map to an array of values in the order they appear. So I need to collect all values for each key and store them in an array.

So the plan is:

1. Remove leading '?' if present.
2. Split the string into pairs by '&', filtering out any empty strings.
3. For each pair:
   a. Split into key and value by the first '='.
   b. If there's no '=', value is empty string.
   c. Process key and value by replacing '+' with space, then decodeURIComponent.
4. For each key, add the value to an object. If the key already exists, append to the array, else create a new array with the value.

Let me think about the code structure.

Initialize an empty object. Then loop through each pair. For each pair, split into key and value. How to split on the first '='? Using split('=', 2) would split into two parts. For example, "key=value" becomes ["key", "value"], and "key" becomes ["key", ""].

So for each pair:

const parts = pair.split('=', 2);
const key = parts[0];
const value = parts[1] || '';

Then process key and value:

key = key.replace(/\+/g, ' ').decodeURIComponent();
value = value.replace(/\+/g, ' ').decodeURIComponent();

Wait, but decodeURIComponent can throw if there's invalid encoding, but the problem probably assumes valid input. So proceed.

Then, add to the result object. Check if the key exists. If it does, if it's a string, convert it to an array and push the new value. If it's already an array, push the new value.

So code steps:

Initialize result as an empty object.

for (const pair of pairs) {
   const parts = pair.split('=', 2);
   const key = parts[0];
   const value = parts[1] || '';
   // process key and value
   const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
   const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
   // add to result
   if (result[key] === undefined) {
      result[key] = decodedValue;
   } else {
      if (Array.isArray(result[key])) {
         result[key].push(decodedValue);
      } else {
         result[key] = [result[key], decodedValue];
      }
   }
}

Wait, but the initial value could be a string, so when adding the second occurrence, we need to convert it to an array. So that's handled.

But wait, in the code above, when the key is first encountered, result[key] is set to decodedValue (a string). Then, when another occurrence comes, we check if it's an array. If not, we convert it to an array and push.

Yes.

Now, putting it all together.

First, handle the leading '?'.

const qsWithoutQuestion = qs.startsWith('?') ? qs.slice(1) : qs;

Then split into pairs by '&', filter out empty strings.

const pairs = qsWithoutQuestion.split('&').filter(pair => pair.length > 0);

Then loop through each pair.

So the code would look like:

export function parseQuery(qs: string): Record<string, string | string[]> {
   const result: Record<string, string | string[]> = {};
   const qsWithoutQuestion = qs.startsWith('?') ? qs.slice(1) : qs;
   const pairs = qsWithoutQuestion.split('&').filter(pair => pair.length > 0);
   for (const pair of pairs) {
      const parts = pair.split('=', 2);
      const key = parts[0];
      const value = parts[1] || '';
      const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
      const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
      if (result[decodedKey] === undefined) {
         result[decodedKey] = decodedValue;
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

Wait, but what if the key is empty? Like if the pair is "=value". Then key is empty string, and value is 'value'. That's allowed, I think.

But the problem says "pairs are separated by '&' and empty pairs are skipped". So empty pairs are skipped, but pairs like "=value" are allowed. So the code handles that.

Testing some cases:

Example 1: qs is "a=1&b=2" → result is {a: "1", b: "2"}.

Example 2: qs is "a=1&a=2" → {a: ["1", "2"]}.

Example 3: qs is "a" → {a: ""}.

Example 4: qs is "a+b=c+d" → decoded key is "a b", value is "c d".

Another case: qs is "?a=1" → after removing ?, pairs is ["a=1"], which becomes {a: "1"}.

Another case: qs is "a=+b" → key is "a", value is "+b". Replacing '+' in value gives " b", then decodeURIComponent would turn that into " b".

Wait, the value is processed by replacing '+' with space first. So for value "+b", replace '+' → " b", then decodeURIComponent. Since " b" is already decoded, it's just " b".

But if the value was "a%2Bb", then replacing '+' gives "a b", then decodeURIComponent would turn that into "a b".

Yes.

So the code seems to handle that.

But wait, the problem says "both key and value are decoded with decodeURIComponent after replacing '+' with a space". So the order is first replace '+' with space, then decodeURIComponent. So the code does that.

Yes.

So this code should work.

But wait, in the code, the key and value are processed as:

key.replace(/\+/g, ' ') → then decodeURIComponent.

Same for value.

Yes.

So that's correct.

Now, check if the code uses only plain TypeScript. No imports, no enums, no namespaces. The function is exported. The code is written correctly.

So the code should be:

export function parseQuery(qs: string): Record<string, string | string[]> {
   const result: Record<string, string | string[]> = {};
   const qsWithoutQuestion = qs.startsWith('?') ? qs.slice(1) : qs;
   const pairs = qsWithoutQuestion.split('&').filter(pair => pair.length > 0);
   for (const pair of pairs) {
      const parts = pair.split('=', 2);
      const key = parts[0];
      const value = parts[1] || '';
      const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
      const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
      if (result[decodedKey] === undefined) {
         result[decodedKey] = decodedValue;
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

Yes. That should be the correct code.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const qsWithoutQuestion = qs.startsWith('?') ? qs.slice(1) : qs;
    const pairs = qsWithoutQuestion.split('&').filter(pair => pair.length > 0);
    for (const pair of pairs) {
        const parts = pair.split('=', 2);
        const key = parts[0];
        const value = parts[1] || '';
        const decodedKey = decodeURIComponent(key.replace(/\+/g, ' '));
        const decodedValue = decodeURIComponent(value.replace(/\+/g, ' '));
        if (result[decodedKey] === undefined) {
            result[decodedKey] = decodedValue;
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