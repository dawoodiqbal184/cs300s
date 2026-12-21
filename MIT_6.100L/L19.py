class Animal(object) :
    def __init__(self, age = 0):
        self.age = age
        self.name = None

    def __str__(self):
        return f"Age : {self.name} and Name : {self.name}"

    def setAge(self,age):
        self.age = age

    def setName(self, name):
        self.name = name

    def getAge(self) :
        return self.age

    def getName(self):
        return self.name

class Cat(Animal) :
    def __init__(self, name,age):
        Animal.__init__(self,age)
        self.setName(name)

    def __str__(self) :
        return f"Meeeooow by {self.name} with age {self.age}"

class Person(Animal) :
    def __init__(self, age , name = ""):
        Animal.__init__(self,age)
        self.name = name
        self.friends = []
        self.pets = []

    def __str__(self) :
        return f"Hello there by {self.getName()} and my age is {self.getAge()}"

    def __sub__(self , a) :
        if type(a) is not Person :
            raise TypeError(str("The object passed is not a person"))
        else :
            return self.age - a.age

    def makePet(self, a) :
        if type(a) is not Cat :
            raise TypeError(str("the object passed is not cat"))
        else :
            self.pets.append(a)

    def showPets(self) :
        for i in range(len(self.pets)) :
            a = str(self.pets[i])
            print(f"{str(self.name)} has pet {a}")

def makePets(d : dict) -> None :
    if not isinstance(d , dict):
        raise TypeError(str("the passed object is not a dictionary of key value pairs"))
    else :
        for key,val in d.items() :
            if not isinstance(key , Person) :
                raise TypeError("The key passed in dictionary is not a person")
            if not isinstance(val, Cat) :
                raise TypeError("The Value passed in dictionary is not a Cat")

            else :
                key.makePet(val)

p1 = Person(18 , "Bob")
p2 = Person(21 , "David")
c1 = Cat("Fluffy" , 2)
c2 = Cat("Kitty" , 1)
d = {p1 : c1 , p2 : c2}
makePets(d)
p1.showPets()
p2.showPets()




            


