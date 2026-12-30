


#MERGE SORT CODE AND HELPER FUNCTIONS STARTS HERE
def mergeSort(a : list) :
    if len(a) <= 1 :
        return a
    
    mid = len(a) // 2
    left = mergeSort(a[:mid])
    right = mergeSort(a[mid:])

    return merge(left,right)

def merge(left , right) -> list :
    merged = []
    i = j = 0
    while i <len(left) and j < len(right) :
        if left[i] < right[j] :
            merged.append(left[i])
            i+= 1

        else :
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])

    return merged
# MERGE SORT CODE AND HELPER FUNCTIONS END HERE


b = [1,5,7,3,2,9]
print(mergeSort(b))