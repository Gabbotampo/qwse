<think>
Okay, I need to write a TypeScript function called parseQuery that takes a string qs and returns a Record with string keys and values that are either string or string array. The function should parse a URL query string. Let me think about the requirements step by step.

First, the input qs might have a leading '?', which should be ignored. So I should start by removing that if present. Then, the query string is split into pairs by '&'. Each pair is a key-value pair separated by '='. But if there's no '=', the key gets an empty string as value.

Also, empty pairs should be skipped. So if a pair is empty, like if there's an '&' with nothing before or after, we ignore it.

Then, for each key-value pair, I need to decode both the key and value using decodeURIComponent, but first replace '+' with space. Wait, the problem says: both key and value are decoded with decodeURIComponent after replacing '+' with a space. So the steps for each part are: replace '+' with space, then decodeURIComponent.

So for example, if the key is "foo+bar", after replacing '+' with space, it becomes "foo bar", then decodeURIComponent would leave it as "foo bar". Similarly for the value.

Now, handling keys that appear multiple times. If a key is repeated, the values should be collected into an array in the order they appear.

So the plan is:

1. Remove the leading '?' if present.
2. Split the string into pairs by '&'.
3. For each pair:
   a. Split into key and value by the first '='. If there's no '=', the value is empty string.
   b. Replace '+' with space in both key and value.
   c. DecodeURIComponent both key and value.
   d. Add to the result object. If the key already exists, push the value into an array; else, set as a single value.

Let me think about edge cases. For example, empty string input. If qs is empty, then after removing '?', it's empty, so no pairs. So return empty object.

Another case: a pair with no '=', like "key". Then value is empty string.

Another case: a pair with multiple '='s, like "key=val=val2". The first '=' splits into key and the rest. So key is "key", value is "val=val2". Then decodeURIComponent on both.

Also, empty pairs: like if there's an '&' with nothing, like "a&", then splitting by '&' would give ["a", ""]. So the empty string pair should be skipped.

So, in code:

First, process the input string. Remove leading '?', then split by '&' into parts.

Then for each part:

- Split into key and value. How? Split on the first '='. So split on '=' once. For example, "key=value" becomes ["key", "value"]. If there's no '=', then the value is the empty string.

So for a part, split into two parts using split('=', 2). That way, if there's no '=', the second part is empty.

Then, for each part, replace '+' with space, then decodeURIComponent.

Then, add to the result.

Now, handling the result. The result is a Record<string, string | string[]>. So for each key, if it's already present, we need to push the value into an array. If not, set it as a single element.

So in code:

Initialize an empty object. Then for each key-value pair:

if the key is already in the object, check if it's a string or array. If it's a string, convert to array and push. If it's an array, push the new value. Otherwise, set as string.

Wait, but in TypeScript, the type is Record<string, string | string[]>, so each key's value is either a string or an array of strings.

So for each key:

if the key exists, check if the current value is an array. If yes, push. If not, convert to array and push. Else, set as a new array with the value.

Alternatively, we can use a Map to collect the values, but since the output is a Record, maybe using an object and checking the type each time.

But in TypeScript, we can handle it by checking if the existing value is an array. Let me think.

Initialize an empty object, say result: Record<string, string | string[]>.

For each key and value:

if (result[key] is undefined) {
   result[key] = value;
} else if (Array.isArray(result[key])) {
   result[key].push(value);
} else {
   result[key] = [result[key], value];
}

Yes, that should work.

Now, putting it all together.

Let me code step by step.

First, remove leading '?'. So:

const query = qs.replace(/^[\?]/, '');

Then split by '&' into parts.

const parts = query.split('&');

Then, for each part in parts:

if the part is empty (like from an empty pair), skip it.

So:

for (const part of parts) {
   if (part === '') continue;
   // process part
}

Then, split the part into key and value.

const [keyPart, valuePart] = part.split('=', 2);

Then, process key and value.

const key = keyPart.replace(/\+/g, ' ').decodeURIComponent();
const value = valuePart ? valuePart.replace(/\+/g, ' ').decodeURIComponent() : '';

Wait, but what if the part has no '=', then valuePart is undefined. So in that case, the value is empty string.

So:

const [keyStr, valueStr] = part.split('=', 2);

Then, for keyStr: replace '+' with space, then decodeURIComponent.

Same for valueStr. If valueStr is undefined, then value is empty string.

So:

const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
const value = valueStr ? decodeURIComponent(valueStr.replace(/\+/g, ' ')) : '';

Wait, but what if valueStr is undefined? Then the value is empty string.

Yes.

Then, add to the result.

Now, the code:

function parseQuery(qs: string): Record<string, string | string[]> {
   const result: Record<string, string | string[]> = {};
   const query = qs.replace(/^[\?]/, '');
   const parts = query.split('&');

   for (const part of parts) {
      if (part === '') continue;
      const [keyStr, valueStr] = part.split('=', 2);
      const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
      const value = valueStr 
         ? decodeURIComponent(valueStr.replace(/\+/g, ' ')) 
         : '';
      if (result[key] === undefined) {
         result[key] = value;
      } else if (Array.isArray(result[key])) {
         result[key].push(value);
      } else {
         result[key] = [result[key], value];
      }
   }
   return result;
}

Wait, but what if the key is not present? Then result[key] is undefined, so we set it to value. If it's already present as a string, then we convert to array and push. Otherwise, if it's an array, push.

Yes.

Testing some cases.

Test case 1: "a=1&b=2" → { a: "1", b: "2" }

Test case 2: "a=1&a=2" → { a: ["1", "2"] }

Test case 3: "a" → { a: "" }

Test case 4: "a+ b= c+ d" → key is "a b", value is " c d" (after decodeURIComponent, but wait: the key is "a+ b" → replace '+' with space → "a b", then decodeURIComponent (which does nothing since it's already decoded). Similarly for value.

Another case: "a=1+2&b=3" → key "a" has value "1+2" → after processing, value is "1 2".

Wait, the valueStr is "1+2", replace '+' with space → "1 2", then decodeURIComponent (which does nothing, since it's already decoded). So the value is "1 2".

Yes.

What about empty query string? qs is "" → query is "", split into parts is [""] → loop skips because part is empty. So returns empty object.

What about "a&b"? Split into ["a", "b"], both processed. So { a: "", b: "" }.

Another case: "a=1&b=2&c" → c has value "".

Yes.

So this code seems to handle all cases.

Now, check if the function is correctly typed. The function returns a Record<string, string | string[]>, which matches the required type.

So the code should be correct.
</think>

```typescript
export function parseQuery(qs: string): Record<string, string | string[]> {
    const result: Record<string, string | string[]> = {};
    const query = qs.replace(/^[\?]/, '');
    const parts = query.split('&');

    for (const part of parts) {
        if (part === '') continue;
        const [keyStr, valueStr] = part.split('=', 2);
        const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const value = valueStr 
            ? decodeURIComponent(valueStr.replace(/\+/g, ' ')) 
            : '';
        if (result[key] === undefined) {
            result[key] = value;
        } else if (Array.isArray(result[key])) {
            result[key].push(value);
        } else {
            result[key] = [result[key], value];
        }
    }
    return result;
}
```