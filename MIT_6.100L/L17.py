import math
class Circle(object):
    def __init__(self, radius):
        """ Initializes self with radius """
        self.r = radius


    def get_radius(self):
        """ Returns the radius of self """
        return self.r

    def set_radius(self, radius):
        """ radius is a number
        Changes the radius of self to radius """
        self.r = radius

    def get_area(self):
        """ Returns the area of self using pi = 3.14 """
        return math.pi * (self.r**2)

    def equal(self, c):
        """ c is a Circle object
        Returns True if self and c have the same radius value """
        if self.r == c.r :
            return True
        return False
    def bigger(self, c):
        """ c is a Circle object
        Returns self or c, the Circle object with the bigger radius """
        if self.r > c.r : return self
        elif self.r == c.r : return 0
        return c


x = 0.0
a = Circle(input("Enter the radius of circle : "))
b = Circle(input("Enter the radius of circle : "))

print("The radius of first circle is : ", a.get_radius())
print("The radius of 2nd circle is : " , b.get_radius())
if a.bigger(b) : print("Circle 1 is bigger than circle 2")
print("Circle 2 is bigger than circle 1")
a.set_radius(input("Enter the value of circle 1 again : "))
print("The radius of first circle is : ", a.get_radius())
print("The radius of 2nd circle is : " , b.get_radius())
if a.bigger(b) : print("Circle 1 is bigger than circle 2")
print("Circle 2 is bigger than circle 1")
