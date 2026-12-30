
class Set :
    def __init__(self , a : list) :
        """The function that creates the set data structure"""
        self.list = a

    def add(self, a : int) :
        """The method that adds the elements in set """
        if a in self.list : 
            raise Exception(print("The set cannot contain the duplicate elements "))
        self.list.append(a)

    def remove(self, a) :
        """The method that remove the specific integer from the set"""
        try :
            if a in self.list :
                self.list.remove(a)
        except ValueError :
            print("The element is not found in the set")
    
    def __str__(self) -> str:
        """The method returns the string representation of set"""
        return str(f"{self.list}")

    def sort(self):
        "The methos that sorts the set elements"
        self.list.sort()


    def size(self) -> int :
        return len(self.list)

    def find(self , num):
        """The method that find the elements and return index """
        try :
            for i in range(len(self.list)):
                if self.list[i] is num :
                    return i

        except ValueError :
            raise Exception(print("The value is not found in set"))

    def findMax(self) :
        return max(self.list)

    def findMin(self) :
        return min(self.list)

b = [1,5,7,3,2,9]
a = Set(b)
print(a)
a.add(4)
print(a)
a.remove(1)
print(a)
a.sort()
print(a)
print(a.size())
print(a.find(10))
print(a.find(2))
