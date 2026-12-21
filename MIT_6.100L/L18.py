import math
class Circle(object):
    def __init__(self, centre , radius):
        """ Initializes self with radius """
        self.radius = radius
        self.centre = centre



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
    
    #def __add__(self, c):
        """ c is a Circle object 
        Returns a new Circle object whose radius is 
        the sum of self and c's radius """
        # your code here

    #def __str__(self):
        #""" A Circle's string representation is the radius """
        # your code here
    
    def is_inside1(self, point )