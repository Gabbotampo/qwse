<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either strings or arrays of strings. Let me think about the requirements.

First, the query string might start with a '?', which I should ignore. So I'll remove that if present. Then, the pairs are separated by '&'. So I'll split the string by '&' to get each key-value pair.

But wait, empty pairs should be skipped. So after splitting, I need to filter out any empty strings. For example, if there's an empty part after splitting, like if the input is "a&", then that's an empty pair which should be skipped.

Each pair is a key and value separated by the first '='. So for each part, split on the first '='. For example, "key=value" becomes key and value. But if there's no '=', then the key is the entire string and the value is empty string.

Then, both key and value need to be decoded with decodeURIComponent, replacing '+' with space. Wait, the problem says to decode after replacing '+' with space. So maybe the steps are: replace '+' with space in the key and value, then decodeURIComponent?

Wait, the description says: "Both key and value are decoded with decodeURIComponent after replacing '+' with a space." So the process is: take the key and value, replace '+' with space, then decodeURIComponent.

Wait, maybe the order is: first replace '+' with space, then decodeURIComponent. Because in URL encoding, '+' is used for space, but when decoding, you first replace '+' with space, then decode other parts. For example, "a+b" becomes "a b" after replacing '+' with space, then decodeURIComponent would handle other parts. Wait, but maybe the correct way is to first replace '+' with space, then decodeURIComponent. So for example, if the key is "key+value", replacing '+' with space gives "key value", then decodeURIComponent would leave it as is. But if the key is "key%20value", then decodeURIComponent would turn that into "key value".

So the steps for each key and value are:

1. Split the pair into key and value parts on the first '='.
2. For each part, replace '+' with space.
3. Then decodeURIComponent on both key and value.

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So maybe the process is: take the key string, replace '+' with space, then decodeURIComponent. Same for value.

So for example, if the key is "key+value", then after replacing '+' with space, it's "key value", then decodeURIComponent would not change it. But if the key is "key%20value", then replacing '+' with space would leave it as "key%20value", then decodeURIComponent would turn it into "key value".

So the steps for each key and value are:

- Split the pair into key and value parts on the first '='.
- For each part, replace '+' with space.
- Then apply decodeURIComponent to both.

So for the pair "key=value", the key is "key", value is "value". But if the pair is "key+value=another", then key becomes "key value", value is "another".

So, how to split on the first '='? For each pair, split into key and value parts. For example, using split('=', 2) would split into two parts. If there's no '=', then the value is empty.

So for each part in the split by '&', we process as follows:

- Split into key and value parts on the first '='.
- If there's no '=', then the value is empty.
- Then, process key and value by replacing '+' with space, then decodeURIComponent.

Once we have the key and value, we need to add them to the result object. If the key already exists, we need to push the value into an array. Otherwise, set it as a string.

So the steps for the function:

1. Remove the leading '?' if present.
2. Split the string by '&' to get each pair.
3. For each pair, split into key and value parts on the first '='.
4. Process key and value by replacing '+' with space, then decodeURIComponent.
5. Add to the result object, handling multiple occurrences by storing in an array.

Let me think about the code structure.

First, the function parseQuery takes a string qs.

We can start by trimming the leading '?'.

So:

const query = qs.replace(/^[\?]/, '');

Wait, but maybe the string is empty. So, after removing the leading '?', we can split by '&' and filter out empty strings.

Then, for each part in the split, process.

So:

const pairs = query.split('&').filter(pair => pair.length > 0);

Then, for each pair in pairs:

Split into key and value. How to split on the first '='?

In JavaScript, split('=', 2) will split into two parts. For example, "a=b=c" would split into ["a", "b=c"], but if there's no '=', then it's ["a"].

So for each pair:

const [keyPart, valuePart] = pair.split('=', 2);

If there's only one part, then valuePart is undefined. So we can set valuePart to empty string.

Then, process keyPart and valuePart.

So:

const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
const value = decodeURIComponent(valuePart.replace(/\+/g, ' '));

Wait, but the problem says that both key and value are decoded with decodeURIComponent after replacing '+' with space. So the order is first replace '+' with space, then decodeURIComponent.

So for each part, replace '+' with space, then decodeURIComponent.

So yes.

Once we have key and value, we need to add them to the result.

So, the result is a Record<string, string | string[]>, which is a map where each key maps to a string or array of strings.

So for each key in the result, if it's already present, we push the value into an array. Otherwise, set it as a string.

So, for example:

const result: Record<string, string | string[]> = {};

for each key and value:

if (result[key] is not present) {
   result[key] = value;
} else {
   if (result[key] is a string) {
      result[key] = [result[key], value];
   } else {
      result[key].push(value);
   }
}

But in TypeScript, how to check if it's a string or array?

So, in code:

for (const pair of pairs) {
   const [keyPart, valuePart] = pair.split('=', 2);
   const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
   const value = decodeURIComponent(value valuePart ? valuePart.replace(/\+/g, ' ') : '');

   // Now handle adding to result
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

Wait, but what if the valuePart is undefined? Because if the split returns only one part, then valuePart is undefined. So in that case, the value is empty string.

So, for the valuePart, we can do:

const value = valuePart !== undefined ? decodeURIComponent(valuePart.replace(/\+/g, ' ')) : '';

Wait, but the code for the value is:

const value = valuePart !== undefined 
   ? decodeURIComponent(valuePart.replace(/\+/g, ' ')) 
   : '';

Wait, but the original pair is split into keyPart and valuePart. So, for example, if the pair is "key", then keyPart is "key", valuePart is undefined. So the value is empty string.

So, the code for value is:

const value = valuePart !== undefined 
   ? decodeURIComponent(valuePart.replace(/\+/g, ' ')) 
   : '';

So, that's correct.

Putting it all together:

function parseQuery(qs: string): Record<string, string | string[]> {
   const query = qs.replace(/^[\?]/, '');
   const pairs = query.split('&').filter(pair => pair.length > 0);
   const result: Record<string, string | string[]> = {};

   for (const pair of pairs) {
      const [keyPart, valuePart] = pair.split('=', 2);
      const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
      const value = valuePart !== undefined 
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

Wait, but what about if the key is empty? The problem says that a key without '=' gets the value "". But the key can be empty? For example, if the pair is "=". Then, keyPart is "", valuePart is "".

But according to the problem statement, the key and value are separated by the first '='. So if the pair is "=", then keyPart is "", valuePart is "".

In that case, the key is empty string, and value is empty string.

But according to the problem, the key can be empty, and it would have value "".

So the code handles that.

Another example: if the query is "a=1&b=2", then the result is {a: "1", b: "2"}.

If the query is "a=1&a=2", then the result is {a: ["1", "2"]}.

If the query is "a", then the key is "a", value is "".

So the code handles that.

What about if there are multiple '=' in the key or value? For example, "key=value=value". The split on first '=' would split into keyPart "key" and valuePart "value=value".

Then, the key is "key", the value is "value=value".

So that's correct.

Another case: "key+value=another+value" would become key "key value", value "another value".

Yes.

So this code should handle all the cases.

Now, test the code.

Let me think of some test cases.

Test case 1: qs is "a=1&b=2".

The code splits into ["a=1", "b=2"].

Each pair is split into keyPart and valuePart.

For "a=1", keyPart is "a", valuePart is "1".

Key becomes decodeURIComponent("a") which is "a".

Value is decodeURIComponent("1") which is "1".

Result is {a: "1", b: "2"}.

Test case 2: qs is "a".

Split into ["a"], split into keyPart "a", valuePart undefined.

Key is "a", value is "".

Result is {a: ""}.

Test case 3: qs is "a=1&a=2".

The first pair is "a=1", result is {a: "1"}.

Second pair is "a=2", so result becomes {a: ["1", "2"]}.

Yes.

Another case: qs is "a+b=c".

Split into ["a+b=c"].

Split into keyPart "a+b", valuePart "c".

Key is decodeURIComponent("a+b".replace('+', ' ')) => "a b".

Value is decodeURIComponent("c") => "c".

So result is { "a b": "c"}.

Another case: qs is "key%20value=value%20another".

After replacing '+' with space, the keyPart is "key value", valuePart is "value another".

DecodeURIComponent on key and value gives "key value" and "value another".

Yes.

So the code should handle that.

Now, what about leading '?'?

If qs is "?a=1", the code replaces the leading '?' and splits into ["a=1"], which is correct.

What about empty string? If qs is "", then after removing '?', it's empty. Split into empty array. So result is empty object.

So the code handles that.

So the code seems to handle all cases.

Now, code structure.

The function is exported, so the module is written as:

export function parseQuery(qs: string): Record<string, string | string[]> {
   // code here
}

So, the code is as written.

Now, check for any possible errors.

In the code, the line:

const value = valuePart !== undefined 
   ? decodeURIComponent(valuePart.replace(/\+/g, ' ')) 
   : '';

But wait, in the code, the valuePart is the second part of the split. So, for example, if the pair is "a=1", then valuePart is "1".

But when we split the pair into keyPart and valuePart, the valuePart is the part after the first '='. So, in the code, for each pair, the split is into keyPart and valuePart.

Yes.

Another thing: the key and value are both processed by replacing '+' with space, then decodeURIComponent.

Yes.

So the code should be correct.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const query = qs.replace(/^[\?]/, '');
    const pairs = query.split('&').filter(pair => pair.length > 0);
    const result: Record<string, string | string[]> = {};

    for (const pair of pairs) {
        const [keyPart, valuePart] = pair.split('=', 2);
        const key = decodeURIComponent(keyPart.replace(/\+/g, ' '));
        const value = valuePart !== undefined 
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