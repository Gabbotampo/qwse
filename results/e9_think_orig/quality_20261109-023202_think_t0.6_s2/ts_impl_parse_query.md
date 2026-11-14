<think>
Okay, I need to write a TypeScript module that exports a function called parseQuery. The function takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about how to approach this.

First, the query string might start with a '?', which I should ignore. So I'll remove that if present. Then, split the string by '&' to get each key-value pair. But I have to handle empty pairs, so maybe filter out any empty strings after splitting.

For each pair, split on the first '=' to separate key and value. If there's no '=', then the value is an empty string. Then, decode both key and value using decodeURIComponent, replacing '+' with space. Wait, the problem says to decode after replacing '+' with space. Wait, the description says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So maybe first replace '+' with space, then decodeURIComponent?

Wait, the exact steps are: key and value are decoded with decodeURIComponent after replacing '+' with a space. So for example, if the key is 'key+val', it becomes 'key val' after replacing '+' with space, then decodeURIComponent. Wait, but decodeURIComponent would handle any other URL-encoded characters. So the process is: for each key and value, first replace '+' with ' ', then apply decodeURIComponent.

Wait, but the order might matter. For example, if the value is 'a%2Bb', then replacing '+' with space would make it 'a b', then decodeURIComponent would turn that into 'a b' (since %2B is '+' in URL encoding). Wait, but maybe the steps are: first replace '+' with space, then decodeURIComponent. So the steps are: take the original key and value strings, replace '+' with space, then decodeURIComponent.

So for each part, split into key and value. Let me think about splitting on the first '='. So for a pair like 'key=value', split into key and value. If there's no '=', then the value is empty. For example, 'key' would become key and empty string.

Once I have the key and value, process them. So for each key, I need to add it to the result object. If the key already exists, append the value to an array. Otherwise, set it as a string.

So, the steps:

1. Remove leading '?' from qs.
2. Split the string into parts by '&' and filter out empty strings.
3. For each part:
   a. Split into key and value by the first '='.
   b. If there's no '=', value is empty string.
   c. Process key and value by replacing '+' with space, then decodeURIComponent.
4. For each key, add to the result. If the key exists, push the value into an array. Otherwise, set as a string.

Now, how to split on the first '='? For a string like 'key=val1=val2', split into key and val1, and the rest is part of the value? Wait, no. The problem says key and value are separated by the first '='. So the first '=' is the separator. So for a pair like 'key=val1=val2', the key is 'key', value is 'val1=val2'.

So splitting on the first '='. So for each part, split into key and value. So using split('=') but taking the first part as key, and the rest joined by '=' as value. Wait, no. For example, if the part is 'key=val1=val2', splitting on '=' gives ['key', 'val1=val2'].

So for each part, split into key and value parts. So key is the first element, value is the rest joined by '='.

Wait, but split('=') would split into an array. So for example, 'a=b=c' would split into ['a', 'b', 'c'].

So the key is the first element, and the value is the rest joined by '='. Wait, but that would be 'b=c' for the value. So for the part, split into key and value by splitting on the first '='. So for a part, split into key and value parts. So, for each part, split on the first '='. So:

const split = part.split('=', 2); // split into two parts at the first '='.

So if the part is 'key=val', split into ['key', 'val']. If the part is 'key', split into ['key', ''].

So that's how to get the key and value.

So then, for each split, process key and value.

Now, processing: replace '+' with space, then decodeURIComponent.

So for key and value, replace all '+' with ' ' first, then decodeURIComponent.

So for example, if the key is 'key+val', after replacing '+' with space becomes 'key val', then decodeURIComponent would leave it as 'key val'.

So for key and value, process them as follows:

function process(s: string): string {
  return decodeURIComponent(s.replace(/\+/g, ' '));
}

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So the steps are: replace '+' with space, then decodeURIComponent.

So that's correct.

Once we have the key and value processed, we need to add them to the result object.

Now, for handling multiple occurrences of the same key: if the key already exists in the result, we need to add the value to an array. Otherwise, set it as a string.

So the result is a Record<string, string | string[]>.

So, in TypeScript, the function can be written as follows:

export function parseQuery(qs: string): Record<string, string | string[]> {
  const result: Record<string, string | string[]> = {};

  // Remove leading '?'
  let query = qs.replace(/^$/, '');
  if (qs.startsWith('?')) {
    query = qs.slice(1);
  }

  // Split by '&' and filter empty
  const parts = query.split('&').filter(part => part.length > 0);

  for (const part of parts) {
    const [key, value] = part.split('=', 2);
    // Process key and value
    const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      // If it's already a string, convert to array and push
      if (typeof result[processedKey] === 'string') {
        result[processedKey] = [result[processedKey], processedValue];
      } else {
        (result[processedKey] as string[]).push(processedValue);
      }
    }
  }

  return result;
}

Wait, but in the code above, when splitting the part into key and value, the split is on '='. For example, if the part is 'key=val', split into ['key', 'val']. But if the part is 'key', split into ['key', ''].

But then, the value is the second part, which could be empty. So that's correct.

But wait, in the code, for the part, after splitting into key and value, the value is the second part. So for example, if the part is 'key', then value is ''. So the code would process that as value being empty string.

But then, the code processes the value by replacing '+' with space and decoding. So for example, if the value is empty string, then processedValue is empty string.

So that's correct.

But what if the part is empty? Well, in the code, parts are filtered to have length > 0, so that's handled.

Wait, the code splits the query into parts with split('&'), then filters out empty parts. So parts is an array of non-empty strings.

Now, testing some cases.

Case 1: qs is 'a=1&b=2' → parsed into {a: '1', b: '2'}

Case 2: qs is 'a&b' → split into ['a', 'b'], then key is 'a', value is 'b' → {a: 'b'}.

Wait, no. Wait, the part is 'a', split into key and value. So part is 'a', split into ['a', ''] → value is empty string. So processed value is empty string. So the result would be {a: ''}.

But according to the problem statement, a key without '=' gets the value "".

Yes, that's correct.

Another case: 'a=1+2&b=3' → key is 'a', value is '1+2' → processed value is '1 2'.

Another case: 'a=+b' → key is 'a', value is '+b' → replace '+' with space → ' b', then decodeURIComponent → ' b'.

Wait, but the code replaces '+' in the value, then decodes. So for the value, the code is:

processedValue = decodeURIComponent(value.replace(/\+/g, ' ')).

So if the value is '+b', replace '+' with space → ' b', then decodeURIComponent → ' b'.

Yes.

Another case: key is 'a+b=c', then key is processed as ' a b', value is 'c'.

So that's handled.

Now, handling multiple same keys.

For example, 'a=1&a=2' → the result should be {a: ['1', '2']}.

In the code, for the first 'a', result['a'] is set to '1'. Then, the second 'a' is added as an array. So the code checks if the key exists. If it's a string, convert to array and push. Otherwise, push to array.

Yes.

Now, what about if the key is not present? Then it's added as a string.

So the code should handle that.

Now, testing the code.

But wait, in the code, the initial query is set as qs.replace(/^$/, ''); which is redundant. Because if qs is empty, then the code would process it. But maybe it's better to just take the qs and remove leading '?'.

Wait, the code starts with:

let query = qs.replace(/^$/, '');

Wait, that's not correct. The replace(/^$/, '') would replace the entire string if it's empty, but that's redundant. Maybe it's better to do:

const query = qs.replace(/^?/, '');

Wait, the original code says:

if (qs.startsWith('?')) {
  query = qs.slice(1);
}

But that's the same as replacing the leading '?'.

So the code can be written as:

const query = qs.replace(/^?/,'');

But perhaps the code in the initial approach is better.

Wait, in the code as written:

The code starts with:

let query = qs.replace(/^$/, '');

But that's not correct. The replace(/^$/, '') would replace the entire string if it's empty. But that's redundant. Maybe the code should be:

let query = qs;

if (qs.startsWith('?')) {
  query = qs.slice(1);
}

But the original code had:

let query = qs.replace(/^$/, '');

Which is perhaps a mistake. Because the replace(/^$/, '') would replace the entire string if it's empty. But that's not needed. So maybe the code should be:

let query = qs;

if (qs.startsWith('?')) {
  query = qs.slice(1);
}

But the original code had:

let query = qs.replace(/^$/, '');

Which is not correct. Because the replace(/^$/, '') would replace the entire string if it's empty. For example, if qs is empty, then query becomes empty. But that's correct. But perhaps the code can be written as:

const query = qs.replace(/^?/,'');

Which removes the leading '?' if present.

So the code can be adjusted to:

const query = qs.replace(/^?/,'');

So that's better. So in the code, perhaps the initial code can be written as:

export function parseQuery(qs: string): Record<string, string | string[]> {
  const result: Record<string, string | string[]> = {};

  const query = qs.replace(/^?/,'');

  const parts = query.split('&').filter(part => part.length > 0);

  for (const part of parts) {
    const [key, value] = part.split('=', 2);
    const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (typeof result[processedKey] === 'string') {
        result[processedKey] = [result[processedKey], processedValue];
      } else {
        (result[processedKey] as string[]).push(processedValue);
      }
    }
  }

  return result;
}

But wait, in the code, if the part is empty, it's filtered out. So parts is an array of non-empty strings.

But what if the query is empty? For example, qs is '?', then query becomes empty string. split('&') gives [''], then filter out parts with length >0 → parts is empty. So the loop doesn't run. The result is empty object. Which is correct.

Another case: qs is empty → query is empty, same result.

Another case: qs is 'a=1', then parts is ['a=1'], split into key 'a' and value '1', processed as 'a' and '1'.

So the code seems correct.

But wait, in the code, the split on '=' is done with split('=', 2). So for a part like 'a=1=2', the split would be ['a', '1=2'].

Yes. So the code correctly splits into key and value parts.

But what if the part has multiple '=' signs? The code handles it by splitting on the first '='.

Yes.

So the code should handle all the cases.

Testing some examples.

Example 1: 'a=1&b=2' → {a: '1', b: '2'}.

Example 2: 'a&b' → {a: '', b: ''}?

Wait, no. Wait, the part is 'a', split into key 'a', value ''. So processedValue is decodeURIComponent(''.replace(...)) which is empty string.

So the result is {a: '', b: ''}?

Wait, no. Wait, the part is 'a', split into key 'a' and value ''. So the code processes the value as empty string. So the result would be {a: '', b: ''}?

No, the part is 'a' and 'b' is part of the split? Wait, no. Wait, if the query is 'a&b', then split by '&' gives ['a', 'b'], then each part is processed.

So for the first part 'a', split into key 'a' and value ''. So processedValue is ''. So result['a'] is ''.

Then the second part 'b' is split into key 'b' and value ''. So result['b'] is ''. So the result is {a: '', b: ''}.

Which is correct according to the problem statement. Because a key without '=' gets the value "".

Another example: 'a=1&b=2&a=3' → {a: ['1', '3'], b: '2'}.

Yes.

Another example: 'key+val=1' → key is processed as 'key val', value is '1'.

Yes.

Another example: 'key=val+1' → key is 'key', value is 'val 1'.

Yes.

So the code seems to handle all cases.

Now, the code uses the split('=') with 2 as the second argument, which splits into two parts. That's correct.

Now, in TypeScript, the function is exported, and uses only plain TypeScript, no imports, enums, etc.

So the code should be correct.

Now, write the code as a TypeScript module, exporting the function.

The code should be in a fenced code block.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  const result: Record<string, string | string[]> = {};

  const query = qs.replace(/^?/,'');

  const parts = query.split('&').filter(part => part.length > 0);

  for (const part of parts) {
    const [key, value] = part.split('=', 2);
    const processedKey = decodeURIComponent(key.replace(/\+/g, ' '));
    const processedValue = decodeURIComponent(value.replace(/\+/g, ' '));

    if (result[processedKey] === undefined) {
      result[processedKey] = processedValue;
    } else {
      if (typeof result[processedKey] === 'string') {
        result[processedKey] = [result[processedKey], processedValue];
      } else {
        (result[processedKey] as string[]).push(processedValue);
      }
    }
  }

  return result;
}
```