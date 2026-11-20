def is_nested(string):
    '''
    Create a function that takes a string as input which contains only square brackets.
    The function should return True if and only if there is a valid subsequence of brackets 
    where at least one bracket in the subsequence is nested.

    is_nested('[[]]') ➞ True
    is_nested('[]]]]]]][[[[[]') ➞ False
    is_nested('[][]') ➞ False
    is_nested('[]') ➞ False
    is_nested('[[][]]') ➞ True
    is_nested('[[]][[') ➞ True
    '''
    # A valid subsequence with nesting means we need to find at least one pair of brackets
    # that are "inside" another pair. Essentially, we need to check if there exists a 
    # valid bracket subsequence that contains at least one nested pair.
    # 
    # One approach: Check if the string contains a valid bracket sequence that has nesting.
    # But the problem says "subsequence", not substring.
    # 
    # Let's think about what "at least one bracket in the subsequence is nested" means.
    # In a valid bracket sequence, nesting means an opening bracket is followed by a closing 
    # bracket that closes a different opening bracket that comes after it.
    # 
    # Actually, let's re-read: "a valid subsequence of brackets where at least one bracket 
    # in the subsequence is nested."
    # 
    # For a subsequence to be valid, it must be a well-formed bracket sequence.
    # For there to be nesting, the subsequence must have at least one pair of brackets 
    # that are nested inside another pair.
    # 
    # Example: '[[]]' has nesting because the inner '[]' is inside the outer '[]'.
    # '[]' is valid but not nested (no nesting).
    # '[][]' is valid but not nested (two separate pairs, no nesting).
    # '[[][]]' has nesting.
    # '[[]][[' - we can take the subsequence '[[]]' from indices 0,1,2,5 which gives '[[]]' with nesting.
    # 
    # So the key insight: we need to find if there exists a valid bracket subsequence that 
    # has at least one nested pair.
    # 
    # A simpler interpretation: the string itself must contain a valid bracket subsequence 
    # that has nesting. But actually, any valid bracket subsequence with length >= 4 can 
    # potentially have nesting. But '[][]' has length 4 and no nesting.
    # 
    # Let's think differently: 
    # - If the string has at least 4 brackets and they can form a nested structure, return True.
    # 
    # Actually, let's use a stack-based approach to find if there's a nested valid subsequence.
    # 
    # Another approach: 
    # A valid subsequence with nesting exists if and only if:
    # 1. The total number of '[' equals the total number of ']' (for a valid subsequence to exist)
    #    Wait, no - we can pick a subsequence, so we don't need all brackets.
    # 
    # Let me think about it more carefully:
    # - We need to find a subsequence that is a valid bracket sequence AND has at least one nested pair.
    # 
    # A valid bracket sequence has nesting if and only if it contains at least one occurrence 
    # of '[[' or ']]' in some sense... No, that's not quite right either.
    # 
    # Let's think about the minimal nested valid sequence: '[[]]' which has nesting.
    # The minimal non-nested valid sequences are: '[]' and '[][]'.
    # 
    # Key observation: A valid bracket subsequence has nesting if and only if it contains 
    # at least two opening brackets that are not adjacent in the subsequence (i.e., there's 
    # something between them), or equivalently, the subsequence is not just a sequence of 
    # disjoint '[]' pairs.
    # 
    # Simpler approach: 
    # Count the maximum number of nested brackets. If we can find at least one instance where 
    # an opening bracket encloses another opening bracket (before its closing), then there's nesting.
    # 
    # Let's use a different strategy: 
    # Find if there exists a valid bracket subsequence with nesting by checking if the string 
    # contains at least one '[' that appears before another '[' which appears before the 
    # corresponding ']' of the first '['.
    # 
    # Actually, the simplest way: 
    # A valid subsequence with nesting exists if and only if:
    # - There are at least 2 '[' and 2 ']' in the string, AND
    # - We can form a nested structure, which requires that some '[' comes before another '[' 
    #   which comes before the matching ']' of the first '['.
    # 
    # Let's implement a check:
    # 1. Find if there's any pair of indices i < j such that s[i] == '[' and s[j] == ']' 
    #    and there exists k with i < k < j such that s[k] == '['. This would mean the bracket 
    #    at i encloses the bracket at k, indicating nesting.
    # 
    # Wait, but we need a valid subsequence. Let's just check if we can extract a nested 
    # valid subsequence.
    # 
    # Simplest correct approach: 
    # Use a stack to process the string and track if we ever have nesting.
    # Nesting occurs when we see an opening bracket while the stack is non-empty 
    # (meaning we're inside another bracket).
    # 
    # But we need a VALID subsequence, not just any nesting.
    # 
    # Let me try this: 
    # - Check if the string has at least one '[' that is followed by another '[' before 
    #   the corresponding ']', and there's a matching ']' for the outer '['.
    # 
    # Actually, let's just implement: 
    # A nested valid subsequence exists if and only if there are at least two '[' and two ']' 
    # and the first '[' has a matching ']' that comes after a second '['.
    # 
    # Here's a clean implementation:
    # Find the first '[' and its matching ']' in a valid subsequence sense, and check if 
    # there's another '[' between them.
    
    # Let's use a different, more robust approach:
    # We'll try to find a nested valid subsequence by:
    # 1. Finding all '[' and ']' indices.
    # 2. Checking if there's a nested structure.
    
    # Simplest correct solution:
    # Return True if there exists i < j < k < l such that s[i]='[', s[j]='[', s[k]=']', s[l]=']'
    # This ensures nesting: the bracket at i encloses the bracket at j, and the bracket at k 
    # closes j, while l closes i.
    
    n = len(string)
    if n < 4:
        return False
    
    # Find if there's a nested pattern: [[ ]]
    # We need to find indices i < j < k < l with s[i]='[', s[j]='[', s[k]=']', s[l]=']'
    for i in range(n):
        if string[i] == '[':
            for j in range(i + 1, n):
                if string[j] == '[':
                    for k in range(j + 1, n):
                        if string[k] == ']':
                            for l in range(k + 1, n):
                                if string[l] == ']':
                                    return True
    return False
