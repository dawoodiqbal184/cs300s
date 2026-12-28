def prefix_max(a: list[int], i: int) -> int:
    """Return index of maximum element in a[0..i].

    Time: Theta(i) | Auxiliary Space: O(i) call stack
    """
    if i > 0:
        j: int = prefix_max(a, i - 1)
        if a[i] < a[j]:
            return j
    return i

a = [1,5,7,9,5,0]
print(prefix_max(a , 4))