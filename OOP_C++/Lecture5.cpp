/*Your task is to prove these memory lifecycles natively in your terminal.
The Requirements:
1) Create four simple C++ classes: Head, Person, Chair, and Room.
2) Give Head and Chair simple constructors and destructors that cout a message (e.g., "Head created", "Head destroyed") so you can track them in the terminal.
3) Composition (Strong): Make Head a direct component of Person. When your Person object is destroyed, Head must automatically be destroyed with it.
4) Aggregation (Weak): Make Chair independent. Pass a pointer of Chair into Room. When Room is destroyed, the Chair destructor must not trigger.
5) The Proof: In your main() function, instantiate a Chair, pass it to a Room, and instantiate a Person. 
Force the destruction of the Room and the Person (either by using delete or scoping).*/

#include <iostream>
#include "head.h"
using namespace std;
int main(){
    Person x;
    Chair *a = new Chair;
    Room b = Room(a);
}
