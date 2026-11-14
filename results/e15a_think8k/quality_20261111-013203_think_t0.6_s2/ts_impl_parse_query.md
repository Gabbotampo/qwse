<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and string or string[] values. Let's think about the requirements.

First, the query string might start with a '?', which we should ignore. So the first step is to check if the string starts with '?', and if so, remove it. Then split the remaining string by '&' to get each key-value pair.

Each pair is separated by '&'. For each pair, we need to split into key and value by the first '='. So for a pair like "key=value", split into key and value. But if there's no '=', then the key is the entire string and the value is empty.

Then, decode the key and value using decodeURIComponent, replacing '+' with space. Wait, the problem says both key and value are decoded with decodeURIComponent after replacing '+' with a space. So first replace '+' with space, then decodeURIComponent?

Wait, the description says: "decoded with decodeURIComponent after replacing '+' with a space." So the process is: for key and value, first replace '+' with space, then apply decodeURIComponent.

So for example, if the key is "key+val", after replacing '+' with space, it becomes "key val", then decodeURIComponent would process any other encoded characters.

So for each key and value, we process them as follows:

- Replace '+' with ' ' in the string.
- Then apply decodeURIComponent.

So for each pair, split into key and value parts. Then process each part.

Now, empty pairs are skipped. So if a pair is empty (like after splitting by '&', if there's an empty string), we ignore it.

Also, keys that appear multiple times should be in an array, preserving order.

So the steps for the function:

1. Remove leading '?' if present.
2. Split the string into parts by '&'.
3. For each part:
   a. Split into key and value by first '='.
   b. If no '=', value is empty.
   c. Process key and value by replacing '+' with space, then decodeURIComponent.
   d. Add to the result object. If key exists, append to array; else, create new entry.

Let's think about splitting the pair into key and value. For example, "key=val" becomes key and val. For "key", it's key and empty value.

So for splitting, we can split on the first '='. So using split('=', 2) would split into two parts. If the split has only one part, then value is empty.

So for each part in the split by '&':

- Split into key and value parts.
- Process key and value.

Now, handling the processing:

function process(s: string): string {
  return decodeURIComponent(s.replace(/\+/g, ' '));
}

So for key and value, apply this function.

Now, building the result object. For each key, if it's already in the object, append the value to the array. Otherwise, set the key with the value as a single-element array.

So, in TypeScript, the result is a Record<string, string | string[]>. So for each key, we check if it exists in the object. If it does, we push the value into the array. If not, we create a new array with the value.

Now, code steps:

- Start with an empty object.
- Iterate over each part in the split by '&'.
- For each part:
   - Split into key and value parts.
   - Process key and value.
   - Add to the result.

Edge cases:

- Empty query string: returns empty object.
- Query string with empty pairs (like "&") are skipped.
- Keys with multiple entries.

Testing some examples:

Example 1: "a=1&b=2" → {a: "1", b: "2"}

Example 2: "a=1&b=2&c" → {a: "1", b: "2", c: ""}

Example 3: "a=1&a=2" → {a: ["1", "2"]}

Another case: "key+val=encoded+value" → key val and encoded value.

Now, code:

function parseQuery(qs: string): Record<string, string | string[]> {
  const result: Record<string, string | string[]> = {};
  // Remove leading '?'
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  // Split by '&'
  const parts = query.split('&');
  for (const part of parts) {
    if (part === '') continue; // skip empty pairs
    const [key, value] = part.split('=', 2);
    const processedKey = process(key);
    const processedValue = value !== undefined ? process(value) : '';
    // Now add to result
    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (Array.isArray(result[processedKey])) {
        (result[processedKey] as string[]).push(processedValue);
      } else {
        result[processedKey] = [result[processedKey], processedValue];
      }
    }
  }
  return result;
}

But wait, the process function needs to be defined. So inside the function, we can have a helper function.

Wait, in TypeScript, can we have a helper function inside the parseQuery function? Yes.

So inside parseQuery:

function process(s: string): string {
  return decodeURIComponent(s.replace(/\+/g, ' '));
}

But since we can't have functions inside functions in some contexts, but in TypeScript, it's allowed.

Wait, in the code, the parseQuery function is exported. So inside parseQuery, we can define process as a nested function.

But in the code, we need to write it all as a single module. So the code would be:

export function parseQuery(qs: string): Record<string, string | string[]> {
  function process(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&');
  for (const part of parts) {
    if (part === '') continue;
    const [key, value] = part.split('=', 2);
    const processedKey = process(key);
    const processedValue = value !== undefined ? process(value) : '';
    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (Array.isArray(result[processedKey])) {
        (result[processedKey] as string[]).push(processedValue);
      } else {
        result[processedKey] = [result[processedKey], processedValue];
      }
    }
  }
  return result;
}

But wait, in the split, if part is empty, we skip. So for example, if the query is "a&", then split into ["a", ""], and the second part is skipped.

Testing that case: "a&" → split into ["a", ""], the second part is skipped.

Now, for the case where key is empty? Like "&key=val" → split into ["", "key=val"], then key is empty string, value is processed.

But according to the problem statement, empty pairs are skipped. So if the part is empty, skip. But if the part is like "key=", then split into key and value. For example, "key=" → key is "key", value is "".

So the code handles that.

Another case: "a=1&b=2&c" → processed as key 'c' with value "".

Now, the code uses split('=', 2) which splits into two parts. So for a part like "key=val", split into ["key", "val"], which is correct. For a part like "key", split into ["key", undefined], so value is undefined, and processedValue is "".

Yes.

Now, the code uses the process function, which replaces '+' with space, then decodeURIComponent.

Testing for "key+val=enc%20ode" → process key: "key val", process value: "encode".

Yes.

Now, the code returns the result object. The keys are processed, and values are processed.

Now, the code uses the Record type, which is correct.

Now, check the types:

- The result is a Record<string, string | string[]>.

In the code, when adding to the result, if the key is not present, it's set to processedValue (string). If present, it's either a string or an array. So when adding, if it's a string, we convert it to an array and push.

Yes.

Now, the code should handle all cases.

Now, write the code as a module, exporting the function.

So the code should be:

export function parseQuery(qs: string): Record<string, string | string[]> {
  function process(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&');
  for (const part of parts) {
    if (part === '') continue;
    const [key, value] = part.split('=', 2);
    const processedKey = process(key);
    const processedValue = value !== undefined ? process(value) : '';
    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (Array.isArray(result[processedKey])) {
        (result[processedKey] as string[]).push(processedValue);
      } else {
        result[processedKey] = [result[processedKey], processedValue];
      }
    }
  }
  return result;
}

Yes, this should work. Now, check for the case where a key is added multiple times.

For example, "a=1&a=2" → result is {a: ["1", "2"]}.

Yes.

Another case: "a=1&a=2&a=3" → array of ["1", "2", "3"].

Yes.

Now, the code uses decodeURIComponent, which is a global function, so no imports needed.

The code uses the Record type, which is available in TypeScript.

So this should satisfy the requirements.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  function process(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&');
  for (const part of parts) {
    if (part === '') continue;
    const [key, value] = part.split('=', 2);
    const processedKey = process(key);
    const processedValue = value !== undefined ? process(value) : '';
    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (Array.isArray(result[processedKey])) {
        (result[processedKey] as string[]).push(processedValue);
      } else {
        result[processedKey] = [result[processedKey], processedValue];
      }
    }
  }
  return result;
}
```