import math

class Fraction(object):
    def __init__(self , numerator, denominator):
        self.numerator = numerator
        self.denominator = denominator

    def __mul__(self, other):
        top = self.numerator * other.numerator
        bottom = self.denominator * other.denominator

        return Fraction(top, bottom)

    def __add__(self, other):
        lcm = self.denominator * other.denominator
        top1 = (lcm/self.denominator) * self.numerator
        top2 = (lcm/other.denominator) * other.numerator
        top = top1 + top2

        return Fraction(top, lcm)

    def __str__(self):
        if self.denominator == 1 : return f"{self.numerator}"
        return f"{self.numerator} / {self.denominator}" 

    def __equ__(self, other):
        if self.numerator / self.denominator == other.numerator / other.denominator :
            return True
        return False

    def __float__(self):
        return self.numerator / self.denominator   
    def getInverse(self) :
        return self.denominator / self.numerator

    def invert(self) -> None:
        self.denominator , self.numerator = self.numerator , self.denominator


a = Fraction(1 , 4)
b = Fraction(2 , 3)
c = a * b
print(c)
