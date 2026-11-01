# Write an approximation algorithm to find the square root of 27. 
# Start with a guess of 0.0, a step of 0.01, and an epsilon of 0.1. 
# Print the final guess.


guess = 0.0
step = 0.01
epsilon = 0.1
guessNum = 0
target = int(input("Enter the number to find the square root : "))
while abs(guess**2 - target) >= epsilon :
    guess += step
    guessNum += 1
print(f"The approximate square root of {target} is {guess} and took {guessNum} guesses.")
