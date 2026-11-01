"""Write a program that uses a functions that takes an unordered list and return a sorted list"""
#--------------------------------Q # 1 -------------------------------------------------------
def makeList(n) -> list:
    x = n
    array = []
    for i in range(0 , len(n)) :
        min = smallest(x)[0]
        x[smallest(x)[1]] = float('inf')
        array.append(min)

    return array


def smallest(n : list) -> tuple:
    min = n[0]
    index = 0
    for i in range(1,len(n)) :
        if n[i] < min :
            min = n[i]
            index = i

    return (min , index)



array = [5 , 6 , 3 , 2 , 1 , 4]
array = makeList(array)

print(f"The new list is : {array}")

