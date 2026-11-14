<think>
Okay, I need to write a TypeScript module that exports a function called parseQuery. The function takes a string qs and returns a Record with string keys and values that are either strings or string arrays. Let me think about how to approach this.

First, the input is a query string. The optional leading '?' should be ignored. So I should start by removing any leading '?' from the input. Like, if the string starts with '?', I can slice it off. But maybe I should check if the string starts with '?' and remove it. So maybe something like: let query = qs.replace(/^(\?)/, '');

Wait, but maybe using split on '&' would be better. Let me think. The pairs are separated by '&'. So I can split the query string into parts using '&' as the delimiter. But first, I need to remove the leading '?' if present.

So first step: process the input string. Remove the leading '?' if any. Then split into parts by '&'.

Then for each part, split into key and value. The key and value are separated by the first '='. So for each part, split on '=' once. So for example, if the part is "key=value", split into key and value. If there's no '=', then the key is the part and the value is empty string.

Wait, the problem says: "A key without '=' gets the value "". So for a part like "key", the value is empty string. So for each part, split into key and value parts. So split on the first '='. So for a part, split into two parts. If there's no '=', then the key is the whole part, and value is empty.

So for each part in the split by '&', process as follows:

Split the part into key and value by splitting on the first '='. So for example, part.split('=', 2) would split into two parts. If there are more than two parts, the rest are ignored. So that's how to split.

Then, decode the key and value. Both are decoded with decodeURIComponent after replacing '+' with space. Wait, the problem says: "decoded with decodeURIComponent after replacing '+' with a space." So first, replace '+' with space in the key and value, then decodeURIComponent.

Wait, the order is important. So for example, if the key is "key+value", replacing '+' with space gives "key value", then decodeURIComponent. Wait, but decodeURIComponent would decode any other percent-encoded characters. So the steps are: take the key string, replace all '+' with space, then decodeURIComponent. Same for the value.

So for each key and value, first replace '+' with space, then decodeURIComponent.

So for example, if the key is "hello+world%20", replacing '+' gives "hello world%20", then decodeURIComponent would turn that into "hello world " (assuming %20 is space).

So the steps for key and value are:

keyStr = part.split('=', 2)[0]
valueStr = part.split('=', 2)[1] || ''

Then, process keyStr and valueStr.

Wait, but split on '=' once. So for a part like "a=b=c", split into ["a", "b=c"], so valueStr is "b=c". But according to the problem statement, the key and value are separated by the first '='. So the rest of the string after the first '=' is considered the value. So that's correct.

So for each part, split into key and value parts.

Once we have key and value, process them.

Now, for each key, if it appears multiple times, we need to collect all values in order. So the result is a Record where each key maps to an array of values, or a single string if it's only once.

So the approach is to create an object (a Record) where each key is mapped to an array. For each key, we push the value into the array. If the key is not present, we create a new array with the value. If it's already present, we add the value to the array.

So the steps:

Initialize an empty object (result: Record<string, string | string[]>).

For each part in the split by '&':

   split into key and value as described.

   process key and value (replace '+' with space, decodeURIComponent)

   add to the result:

      if the key is already in the result, push the value into the array.

      else, set the key to an array containing the value.

But wait, what if the key is present once, and then again. So the array will have multiple entries.

Now, the problem says that the key and value are decoded with decodeURIComponent after replacing '+' with space. So the processing steps for key and value:

key = keyStr.replace(/\+/g, ' ').decodeURIComponent()

Same for value.

Wait, but the problem says: "both key and value are decoded with decodeURIComponent after replacing '+' with a space."

So the order is: first replace '+' with space, then decodeURIComponent.

So for example, if the key is "key+value", replace '+' with space gives "key value", then decodeURIComponent (which would decode any other percent-encoded characters).

So for each key and value:

key = decodeURIComponent(keyStr.replace(/\+/g, ' '))

value = decodeURIComponent(valueStr.replace(/\+/g, ' '))

Wait, but the valueStr may have '+' as well. So yes.

So, for each part, split into keyStr and valueStr. Then process them.

Now, handling empty pairs. The problem says "empty pairs are skipped". So what's an empty pair? Like, if a part is empty, like if the query string is "a&", then that part is empty. So we need to skip processing that part.

So, for each part in the split by '&', if the part is empty, skip it.

So, after splitting the query string by '&', we need to filter out any empty strings.

Wait, for example, if the original query is "a=&b", then splitting by '&' gives ["a", "", "b"]. So the empty string is part of the split. So we need to check if the part is empty, and if so, skip it.

So, for each part in the split:

   if part is empty, skip.

Else:

   split into key and value.

So, the code steps:

First, process the input string.

Let me code that:

function parseQuery(qs: string): Record<string, string | string[]> {
    // Remove leading '?'
    let query = qs.replace(/^(\?)/, '');
    // Split into parts by '&'
    const parts = query.split('&');
    const result: Record<string, string | string[]> = {};

    for (const part of parts) {
        if (part === '') continue; // skip empty pairs
        // split into key and value
        const [keyStr, valueStr] = part.split('=', 2);
        // process key and value
        let key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        let value = decodeURIComponent(valueStr.replace(/\+/ valueStr is undefined? So, if part is split into keyStr and valueStr, then valueStr is the second part. But if there's no '=', then valueStr is undefined. So in that case, valueStr is undefined, and we can set it to empty string.

        // Wait, part.split('=', 2) returns an array of length 1 or 2. So for example, if part is "key", then split returns ["key"], and valueStr is undefined. So in that case, valueStr is undefined, so we need to set it to empty string.

        // So:

        const valueStr = part.split('=', 2)[1] || '';
        // Wait, no. The split is done as [keyStr, valueStr], but if there's no '=', then part.split('=', 2) returns [keyStr], and the second element is undefined. So, in that case, valueStr is undefined. So, for the valueStr, we can take the second element of the split, or empty string if it's not present.

        // So, for the keyStr and valueStr:

        const [keyStrPart, valueStrPart] = part.split('=', 2);
        const key = decodeURIComponent(keyStrPart.replace(/\+/g, ' '));
        const value = decodeURIComponent(valueStrPart.replace(/\+/g, ' '));

        // Wait, but what if valueStrPart is undefined? Like, if the part is "key", then split returns ["key"], so valueStrPart is undefined. So in that case, valueStrPart is undefined, and we need to replace it with empty string.

        // So:

        const valueStrPart = part.split('=', 2)[1] || '';
        const value = decodeURIComponent(valueStrPart.replace(/\+/g, ' '));

        // Wait, but maybe it's better to split into key and value parts first. Let me think.

        // So, for each part:

        const [keyStr, valueStr] = part.split('=', 2);
        // if there is no '=', then valueStr is undefined. So we can set valueStr to empty string.

        // So:

        const valueStr = part.split('=', 2)[1] || '';

        // Then process key and value.

        // So, keyStr is part.split('=', 2)[0], which is the first part. So:

        const keyStr = part.split('=', 2)[0];
        const valueStr = part.split('=', 2)[1] || '';

        // But that's redundant. Maybe better to split once.

        // So, perhaps:

        const splitResult = part.split('=', 2);
        const keyStr = splitResult[0];
        const valueStr = splitResult[1] || '';

        // Then process keyStr and valueStr.

        // So, for keyStr and valueStr:

        const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
        const value = decodeURIComponent(valueStr.replace(/\+/g, ' '));

        // Now, add to the result.

        // Now, check if the key is already in the result.

        if (result.hasOwnProperty(key)) {
            // if it's already present, push the value into the array.
            // but if the value is a string, we need to convert it to an array.
            if (typeof result[key] === 'string') {
                result[key] = [result[key], value];
            } else {
                result[key].push(value);
            }
        } else {
            // if not present, set it to an array containing the value.
            result[key] = [value];
        }

        // Wait, but what if the key is present but with an array? So for example, if the key is already in the result as an array, we push the value into it. Otherwise, if it's a string, convert to array and push. But the initial value is a string.

        // So, the code for adding to the result:

        if (result[key]) {
            // if the key exists, check if it's an array or a string.
            // if it's a string, convert to array and add the value.
            if (Array.isArray(result[key])) {
                result[key].push(value);
            } else {
                result[key] = [result[key], value];
            }
        } else {
            // else, set to an array with the value.
            result[key] = [value];
        }

        // Wait, but the initial value of result is an empty object. So for the first time, result[key] is undefined. So the code above would check if result[key] exists. So for example, when the key is not present, result[key] is undefined. So the code would do:

        if (result[key]) { ... } else { ... }

        But wait, the code is checking if the key exists in the result. So for example, if the key is not present, then result[key] is undefined. So the code would go into the else block and set result[key] to [value].

        But in the code above, the key is the key variable, which is the processed key (after decoding and replacing '+' with space).

        Wait, but in the code, the key is the processed key, and the value is the processed value.

        So, the code for adding to the result:

        if (result[key]) {
            // existing key
            if (Array.isArray(result[key])) {
                result[key].push(value);
            } else {
                // it's a string, convert to array
                result[key] = [result[key], value];
            }
        } else {
            // not existing, set to array
            result[key] = [value];
        }

        But in TypeScript, the result is of type Record<string, string | string[]>.

        So, when we assign result[key] = [value], which is an array of strings, that's okay.

        So, putting it all together.

        Now, let's think about the steps again.

        Let me code this.

        So, the function:

        export function parseQuery(qs: string): Record<string, string | string[]> {
            let query = qs.replace(/^(\?)/, '');
            const parts = query.split('&');
            const result: Record<string, string | string[]> = {};

            for (const part of parts) {
                if (part === '') continue;
                const splitResult = part.split('=', 2);
                const keyStr = splitResult[0];
                const valueStr = splitResult[1] || '';
                const key = decodeURIComponent(keyStr.replace(/\+/g, ' '));
                const value = decodeURIComponent(valueStr.replace(/\+/g, ' '));

                if (result[key]) {
                    if (Array.isArray(result[key])) {
                        result[key].push(value);
                    } else {
                        result[key] = [result[key], value];
                    }
                } else {
                    result[key] = [value];
                }
            }

            return result;
        }

        Wait, but what if the key is not present in the result? For example, the first time, result[key] is undefined. So in the else clause, we set result[key] to [value]. Which is correct.

        But wait, the code uses 'result[key]' which is the key variable. But what if the key is undefined? Well, keyStr is split from the part. For example, if the part is empty, but we already skipped parts that are empty. So, for each part, part is not empty. So splitResult[0] is the keyStr, which is non-empty? No. For example, if the part is "a=b", then splitResult[0] is 'a', splitResult[1] is 'b'. But if the part is "a", splitResult[0] is 'a', splitResult[1] is undefined. So keyStr is 'a', which is valid. So key is the decoded key.

        Now, what if the keyStr is empty? Like, if the part is "=value". Then splitResult[0] is '', splitResult[1] is 'value'. So keyStr is empty. So key would be decodeURIComponent(''.replace(/\+/g, ' ')) which is ''. So that's allowed. So the key can be an empty string.

        So that's okay.

        Now, testing some cases.

        For example, input is "a=1&b=2", the result should be {a: "1", b: "2"}.

        If the input is "a=1&a=2", then the result should be {a: ["1", "2"]}.

        If the input is "a", the result is {a: [""]}.

        If the input is "a+b=c", then keyStr is "a+b", which after replacing '+' with space becomes "a b", then decodeURIComponent gives "a b". Similarly for value.

        So that seems correct.

        Now, the code.

        Wait, in the code, when we split the part into keyStr and valueStr, the split is done with split('=', 2). So split into two parts. So for example, part is "a=1=2", split into ["a", "1=2"], so valueStr is "1=2".

        So, the code processes that correctly.

        So, the code seems to handle that.

        Now, the function returns the result.

        Now, the problem says that the function should return Record<string, string | string[]>. So, in the code, the result is an object where each key is a string, and the value is either a string or an array of strings.

        But in the code, for each key, the value is an array. So, for example, if a key appears once, the value is an array with one element. But the problem says that a key that appears once maps to a string. So, the code is returning arrays for all keys, even if they appear once.

        Wait, the problem says: "A key that appears more than once maps to an array of its values in order of appearance."

        So, if a key appears once, it should be a string. But in the code, it's stored as an array with one element. So, perhaps the code should check if the array has one element and return the string instead.

        Wait, but the problem says that the return type is Record<string, string | string[]>. So, if a key appears once, the value is a string. If it appears multiple times, it's an array.

        So, the code as written would have all keys as arrays, even if they appear once. Which would not match the required return type.

        Oh, right! So the code is incorrect here. Because in the code, when a key appears once, it's stored as an array with one element, but the problem expects it to be a string.

        So, the code needs to be adjusted. So, for example, when a key is added once, it's a string, and when added again, it's an array.

        So, the code needs to check if the key already exists, and if it's a string, then convert it to an array and push the new value. Otherwise, if it's an array, push the new value.

        So, the code should be:

        if (result[key] is a string) {
            result[key] = [result[key], value];
        } else if (result[key] is an array) {
            result[key].push(value);
        } else {
            result[key] = [value];
        }

        But how to handle that in TypeScript.

        So, the code for adding to the result:

        if (result[key] !== undefined) {
            if (typeof result[key] === 'string') {
                result[key] = [result[key], value];
            } else {
                // it's an array, push the value
                (result[key] as string[]).push(value);
            }
        } else {
            result[key] = [value];
        }

        Wait, but in the code, the initial value is undefined. So, for the first time, the key is not present, so result[key] is undefined. So, in the else clause, we set it to [value], which is an array.

        Then, when the key is added again, the