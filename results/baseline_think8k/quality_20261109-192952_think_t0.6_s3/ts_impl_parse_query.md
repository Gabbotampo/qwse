<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about the requirements.

First, the input is a URL query string. The function should ignore any leading '?'. So if the input starts with '?', I should remove that. Then, the query string is split by '&' into pairs. Each pair is a key-value pair separated by '='. But if there's no '=', the key gets an empty string as value.

Also, empty pairs should be skipped. So if there's an '&' with nothing before or after, like '&=' or '=', those should be ignored. Wait, but the problem says empty pairs are skipped. So for example, if there's a pair like '=', that's an empty pair and should be skipped. So I need to split the query into parts separated by '&' and then process each part.

Each part is a key-value pair. So for each part, split on the first '='. So if the part is 'key=value', split into key and value. If there's no '=', then the value is empty. Then, both key and value are decoded using decodeURIComponent, replacing '+' with space. Oh, wait, the problem says that after replacing '+' with space, then decodeURIComponent. Wait, the description says: "decoded with decodeURIComponent after replacing '+' with a space." So first, replace all '+' with spaces, then decodeURIComponent.

Wait, the exact wording is: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the process is: take the key and value, replace '+' with space, then apply decodeURIComponent. Or is it that the key and value are first decoded, but the '+' is replaced with space before decoding? Let me read again.

The problem says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the steps are: for key and value, first replace all '+' with spaces, then apply decodeURIComponent. So for example, if the key is 'key+val', it becomes 'key val' after replacing '+' with space, then decodeURIComponent. Wait, but decodeURIComponent would decode any other percent-encoded characters. So the process is: replace '+' with space, then decodeURIComponent.

So for each part, split into key and value parts. Then process each part by replacing '+' with space, then decodeURIComponent.

So, let's outline the steps:

1. Remove leading '?' from the input string. So if the input starts with '?', we take the substring from index 1 onwards.

2. Split the remaining string into parts by splitting on '&'. For each part, if it's empty (like if there's an empty pair), skip it.

3. For each part, split into key and value by splitting on the first '='. So if the part is 'key=val', split into key and val. If there's no '=', then the value is empty string.

4. Then, process the key and value: replace '+' with space, then decodeURIComponent.

5. Then, add to the result object. If the key already exists, append the value to an array. Otherwise, set it as a string.

So, how to split on the first '='? For a given part string, split into key and value. For example, part.split('=', 2) would split into two parts. If there's more than one '=', the rest is considered as value. So for 'key=val1=val2', split into key and 'val1=val2'.

So for each part, split into key and value parts using split('=', 2).

Now, the code steps.

First, process the input string. Let's take the input qs. If it starts with '?', we take the substring from 1. Then split into parts by '&'.

For example, qs could be 'a=1&b=2', which after removing '?' becomes 'a=1&b=2', then split into ['a=1', 'b=2'].

For each part in parts:

- if part is empty (like if there's an empty pair), skip.

Then for each part, split into key and value.

So, let's split on the first '='. So:

const [keyPart, valuePart] = part.split('=', 2);

If there's no '=', then valuePart is undefined. So in that case, valuePart is empty string.

Wait, for example, part is 'key', then split into ['key', undefined]. So, we can check if valuePart is undefined, then set it to empty string.

Then, process keyPart and valuePart.

But wait, the keyPart and valuePart may have '+' which need to be replaced with space.

So, for key and value, we process them as follows:

function decode(s: string): string {
  return decodeURIComponent(s.replace(/\+/g, ' '));
}

So, for the key, we take keyPart, replace '+' with space, then decodeURIComponent.

Same for the valuePart.

So, the key is decode(keyPart), and the value is decode(valuePart).

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So, the key and value are processed the same way.

So, for example, if the key is 'key+val', it becomes 'key val' after replacing '+' with space, then decoded. But if the key is 'key%20val', then decodeURIComponent would turn it into 'key val'.

So, the code for processing each part is:

const key = decode(keyPart);
const value = decode(valuePart);

Then, add to the result.

Now, the result is a Record<string, string | string[]>.

So, for each key, if it's already in the result, we push the value to the array. Else, we set it as a string.

So, the function can be implemented with an object, and for each key, check if it's present. If it is, push the value, else set it.

Now, let's code this.

First, the function parseQuery takes qs: string.

We can start by trimming the leading '?'.

const query = qs.startsWith('?') ? qs.slice(1) : qs;

Then, split into parts by splitting on '&' and filtering out empty strings.

const parts = query.split('&').filter(part => part !== '');

Then, for each part in parts:

for (const part of parts) {
  const [keyPart, valuePart] = part.split('=', 2);
  const key = decode(keyPart);
  const value = decode(valuePart || '');

  // then add to the result
}

Wait, but for valuePart, if part is split into [keyPart, valuePart], then if there's no '=', valuePart is undefined. So, in that case, value is empty string.

So, for example, if part is 'key', then valuePart is undefined, so value is decode('').

So, the code for value is:

const value = decode(valuePart || '');

Wait, but valuePart could be undefined. So, in that case, we take the empty string.

So, the code for processing each part is:

Now, the decode function can be a helper function inside the parseQuery function.

But since we can't have helper functions inside the function if we are using plain TypeScript (but that's allowed).

So, inside the parseQuery function, we can have:

function decode(s: string): string {
  return decodeURIComponent(s.replace(/\+/g, ' '));
}

But wait, the code is inside the function. So, in TypeScript, that's allowed.

So, putting it all together.

Now, the code outline:

export function parseQuery(qs: string): Record<string, string | string[]> {
  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&').filter(part => part !== '');

  const result: Record<string, string | string[]> = {};

  for (const part of parts) {
    const [keyPart, valuePart] = part.split('=', 2);
    const key = decode(keyPart);
    const value = decode(valuePart || '');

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

But wait, the decode function needs to be defined. So inside the parseQuery function, we can define it as a helper.

Wait, but in TypeScript, functions can be declared inside other functions. So:

export function parseQuery(qs: string): Record<string, string | string[]> {
  function decode(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&').filter(part => part !== '');

  const result: Record<string, string | string[]> = {};

  for (const part of parts) {
    const [keyPart, valuePart] = part.split('=');
    const key = decode(keyPart);
    const value = decode(value/valuePart || '');

    // Wait, the split is on '=', but split with 2 arguments. Oh, the split is split('=', 2). So, the code should be:

    const [keyPart, valuePart] = part.split('=', 2);

    // So, for example, if part is 'key=val1=val2', split into ['key', 'val1=val2'].

    // Then, key is decode(keyPart), value is decode(valuePart || '').

    // So, the code for value is decode(valuePart || '') ?

    // Because if valuePart is undefined (when there is no '='), then we take empty string.

    // So, the code should be:

    const key = decode(keyPart);
    const value = decode(valuePart || '');

    // Then, process into the result.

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

Wait, but in the code above, the split is split('=', 2). So, for example, if the part is 'a=bc=de', split into ['a', 'bc=de'].

So, that's correct.

But in the code, the split is done as part.split('=', 2). So, the code for the split is:

const [keyPart, valuePart] = part.split('=', 2);

Yes.

Now, what about if the part is empty? Well, in the parts array, we have already filtered out empty parts, because parts is query.split('&').filter(part => part !== '').

So, for each part in parts, it's non-empty.

So, the code should handle that.

Now, testing some cases.

Test case 1: qs is 'a=1&b=2'

After removing '?', it's 'a=1&b=2'.

Split into ['a=1', 'b=2'].

Each part is split into keyPart and valuePart.

keyPart is 'a', valuePart is '1'.

Decode key: 'a', value: '1'.

Result is {a: '1', b: '2'}.

Another test case: qs is 'a&b=c'.

Split into ['a', 'b=c'].

First part 'a' is split into keyPart 'a', valuePart undefined. So value is decode('') which is empty string. So key 'a' is added with value ''.

Second part 'b=c' is split into keyPart 'b', valuePart 'c'. So added as 'b': 'c'.

Result is {a: '', b: 'c'}.

Another case: qs is 'a=1&a=2'.

Split into ['a=1', 'a=2'].

First part: key 'a', value '1'.

Second part: key 'a', value '2'. So result is {a: ['1', '2']}.

Another case: qs is 'a+val=1' → after replacing '+' with space, becomes 'a val', then decodeURIComponent. So key is 'a val', value is '1'.

Another case: qs is 'a=+b' → keyPart is 'a', valuePart is '+b'. Decode valuePart: replace '+' with space, so becomes ' b', then decodeURIComponent. So value is ' b'.

Wait, decodeURIComponent('+b') would be ' b'? Let me think.

Wait, the code for decode is:

function decode(s: string): string {
  return decodeURIComponent(s.replace(/\+/g, ' '));
}

So, for example, if s is '+b', then replace '+' with space → ' b', then decodeURIComponent. Since ' b' is not percent-encoded, it's decoded as ' b'.

So the value is ' b'.

So the code seems correct.

Now, what about if the key is empty? Like qs is '=val' → keyPart is '', valuePart is 'val'. Decode key is '' (since decodeURIComponent('') is '').

So the key is empty string, and value is 'val'.

So the function will have an entry for key '' with value 'val'.

That's correct.

Another case: qs is 'a=1&b=2&c' → split into parts ['a=1', 'b=2', 'c'].

Third part 'c' is split into keyPart 'c', valuePart undefined → value is ''.

So the result is {a: '1', b: '2', c: ''}.

So the code seems to handle that.

Now, the code for the function.

Now, the code is written in TypeScript, and the return type is Record<string, string | string[]>, which is correct.

Now, the code should be written as a module, but the function is exported. The code is in a TypeScript module.

But the problem says to use only plain TypeScript, no imports, no enums, no namespaces. So the code should be written as a single function.

So, the code is:

export function parseQuery(qs: string): Record<string, string | string[]> {
  function decode(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&').filter(part => part !== '');

  const result: Record<string, string | string[]> = {};

  for (const part of parts) {
    const [keyPart, valuePart] = part.split('=', 2);
    const key = decode(keyPart);
    const value = decode(valuePart || '');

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

Wait, but in the code, when we split part into keyPart and valuePart, the split is with 2 arguments. So part.split('=', 2) splits into at most two parts.

Yes.

Now, the code seems to handle all the cases.

But wait, what if the part is something like 'key=val&another'? Well, the split on '&' is done first, so each part is processed as a separate pair.

Yes.

So, the code should be correct.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
  function decode(s: string): string {
    return decodeURIComponent(s.replace(/\+/g, ' '));
  }

  const query = qs.startsWith('?') ? qs.slice(1) : qs;
  const parts = query.split('&').filter(part => part !== '');

  const result: Record<string, string | string[]> = {};

  for (const part of parts) {
    const [keyPart, valuePart] = part.split('=', 2);
    const key = decode(keyPart);
    const value = decode(valuePart || '');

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