<think>
Okay, I need to write a TypeScript module that exports a function called parseQuery. The function takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the query string might start with a '?', so I should remove that if it's there. So I'll check if the first character is '?' and slice it off. Then split the remaining string by '&' to get each key-value pair.

For each pair, I need to split into key and value. The first '=' separates them. If there's no '=', then the value is an empty string. So for each pair, split on the first '='. Maybe using split('=', 2) would help here. That way, if there's no '=', the second part is undefined, so I can default to empty string.

Then, decode the key and value. The problem says to replace '+' with space first, then decodeURIComponent. Wait, the order is important. So for both key and value, I need to replace '+' with space, then decodeURIComponent.

Wait, the instructions say: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So first replace '+' with space, then decodeURIComponent. So for example, if the key is 'a+b', after replacing '+' becomes 'a b', then decodeURIComponent would leave it as 'a b'.

So for each part, I'll process them like this: take the string, replace '+' with ' ', then decodeURIComponent.

Once I have the key and value, I need to add them to the result object. If the key already exists, I need to push the value into an array. If it's the first occurrence, create an array with the value. Otherwise, append.

So the steps are:

1. Remove leading '?' if present.
2. Split into pairs by '&'.
3. For each pair:
   a. Split into key and value by first '='.
   b. Process key and value by replacing '+' with space, then decodeURIComponent.
   c. Add to the result object, handling multiple values.

Let me think about edge cases. For example, empty pairs like '' (if there's an & with nothing) should be skipped. So if after splitting by '&' we have an empty string, we ignore it.

Another case: a key with no '='. Like 'key'. Then value is empty string.

Another case: same key appearing multiple times. So the result should be an array.

Let me outline the code structure.

Start with the function parseQuery(qs: string): Record<string, string | string[]>.

Inside the function:

- Remove leading '?'.
- Split into pairs.

Initialize an empty object, result: Record<string, string | string[]>.

Loop through each pair in the pairs array.

For each pair:

- Split into key and value parts. Split on '=' with max split 2. So parts = pair.split('=', 2).

If parts.length is 1, then key is parts[0], value is empty string.

Else, key is parts[0], value is parts[1].

Then process key and value:

key = key.replace(/\+/g, ' ').decodeURIComponent();

Same for value.

Wait, but in TypeScript, decodeURIComponent is a function. So for each part, we need to call decodeURIComponent after replacing '+'.

So:

const key = decodeURIComponent(pair.split('=', 2)[0].replace(/\+/g, ' '));
Wait, no. Wait, the pair is split into parts. Let me rephrase:

For the pair:

const [keyPart, valuePart] = pair.split('=', 2);

Then:

const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
const value = decodeURIComponent(valuePart.replace(/\+/g, ' ')) if valuePart exists, else empty string.

Wait, but if there's no valuePart, then value is empty string.

So in code:

let key: string;
let value: string;

if (parts.length === 1) {
  key = parts[0];
  value = '';
} else {
  key = parts[0];
  value = parts[1];
}

Then process key and value.

Wait, but parts could be empty. For example, if the pair is empty, like ''. Then split would give ['', '']? Or if the pair is empty string, then split would give ['', '']? Or maybe ['', '']?

Wait, if the pair is empty string, then split('=', 2) would return ['', '']? Let me check. For example, ''.split('=', 2) is ['', '']? Or ['', '']? Wait, no. Let's think: splitting an empty string by '=' gives ['', '']? Because the split method splits the string into parts. So for example, 'a=b=c'.split('=', 2) gives ['a', 'b=c']. So for an empty string, ''.split('=', 2) returns ['', '']? Or ['', '']? Wait, the split method returns an array of substrings. So for an empty string, splitting by '=', the result is ['', '']? Or ['', '']? Wait, no. Let me think: if the string is empty, then splitting by '=' gives an array with one element, which is the empty string. But when you split with maxSplit=2, it's still the same. So ''.split('=', 2) is ['', '']? Or ['', '']?

Wait, no. Let's take an example. Let's say the string is empty. So ''.split('=', 2) would split into ['', '']? Because the split occurs at the first '=', but there are none. So the result is an array with one element, which is the original string. But since maxSplit is 2, it would split into ['', '']? Wait, no. The split method with maxSplit=2 will split the string into at most 2 parts. For an empty string, there's nothing to split, so it returns an array with one element: the empty string. So parts would be ['', '']? No, parts would be ['', '']? Wait, no. Let me think again.

Suppose the input is ''. Split by '=', maxSplit=2. Since there are no '=', the split returns an array with one element: the original string. So parts is ['']. So parts.length is 1.

So in that case, the code would take keyPart as '', value as empty string.

But in that case, the pair is empty, so we should skip it. So in the loop, for each pair, first check if it's empty. If it's empty, skip processing.

So perhaps before splitting, check if the pair is empty. So:

for (const pair of pairs) {
  if (pair === '') continue;
  // process the pair
}

So that handles empty pairs.

So putting it all together:

function parseQuery(qs: string): Record<string, string | string[]> {
  let result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&');
  
  for (const pair of pairs) {
    if (pair === '') continue;
    const parts = pair.split('=', 2);
    let keyPart = parts[0];
    let valuePart = parts.length === 2 ? parts[1] : '';
    
    // Process key and value
    const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
    const value = decodeURIComponent(valuePart.replace(/\+/g, ' '));
    
    // Add to result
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

Wait, but in the case where the key already exists, but the value is a string, we need to convert it into an array and push the new value. Otherwise, if it's already an array, just push.

But in the code above, when result[key] is not undefined, check if it's an array. If yes, push. Else, create an array with the existing value and the new value.

But what if the existing value is a string? Then we need to convert it into an array.

Yes. So that logic works.

Testing some examples.

Test case 1: qs = 'a=1&b=2'

After processing, result is { a: '1', b: '2' }

Test case 2: qs = 'a=1&a=2' → { a: ['1', '2'] }

Test case 3: qs = 'a=' → key is 'a', value is '' (since valuePart is empty string. decodeURIComponent(''.replace('+', ' ')) is ''.

Test case 4: qs = 'a+b=c+d' → key is 'a b', value is 'c d'.

Test case 5: qs = '?a=1' → query is 'a=1', processed as before.

What about empty qs? Like qs = '' → pairs is [''], then skipped. So returns empty object.

Another case: qs = 'a=1&b=2&c=' → c's value is ''.

Another case: qs = 'a=+b' → key is 'a', value is ' b' (since '+' is replaced with space, then decoded. Wait, the valuePart is '+b', replace '+' with space → ' b', then decodeURIComponent. Since there's no % encoding, it's ' b'.

Yes.

Now, what about keys that have '+' in them? For example, 'key+with+plus=1' → key becomes 'key with plus', value is '1'.

Yes.

So the code seems to handle that.

Now, what about the order? The problem says that if a key appears multiple times, the array should be in order of appearance. Since we process the pairs in order, and for each occurrence, we append to the array, the order is preserved.

Yes.

Now, the code uses decodeURIComponent. But what if the key or value has some encoding? For example, 'a%20b' would be decoded to 'a b'.

Yes, that's correct.

So the code seems to handle all cases.

Now, let's check the code again.

Wait, in the code, after splitting the pair into parts, we take parts[0] as keyPart, and parts[1] as valuePart if exists.

Then, we process keyPart and valuePart by replacing '+' with space, then decodeURIComponent.

Yes.

So the code is correct.

Now, the function is exported as part of a module. The user says to use only plain TypeScript, no imports. So the code should be written as a module, but since there are no imports, it's okay.

So the final code would be:

export function parseQuery(qs: string): Record<string, string | string[]> {
  let result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&');
  
  for (const pair of pairs) {
    if (pair === '') continue;
    const parts = pair.split('=', 2);
    let keyPart = parts[0];
    let valuePart = parts.length === 2 ? parts[1] : '';
    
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

Wait, but in TypeScript, the Record type is used. But the user says to use plain TypeScript, no imports. So assuming that Record is available. Since the user didn't mention any imports, and Record is a built-in type in TypeScript, this should be okay.

Yes.

So this should be the correct code.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  let result: Record<string, string | string[]> = {};
  let query = qs.startsWith('?') ? qs.slice(1) : qs;
  const pairs = query.split('&');
  
  for (const pair of pairs) {
    if (pair === '') continue;
    const parts = pair.split('=', 2);
    let keyPart = parts[0];
    let valuePart = parts.length === 2 ? parts[1] : '';
    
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