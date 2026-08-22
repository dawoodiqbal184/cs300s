#ifndef HEAD_H
#define HEAD_H
#pragma once
#include <iostream>
using namespace std;

class Head{
    public : 
    Head(){
        cout << "Head has been created\n";
    }
    ~Head(){
        cout << "Head has been destroyed\n";
    }
};

class Person{
        Head part;
    public :

    Person(){
        cout << "Person was created\n";
    }

    ~Person(){
        cout << "Person was destroyed\n";
    }
};

class Chair{
    public : 
    Chair(){
        cout << "Chair was created \n";
    }
    ~Chair(){
        cout << "Chair was detroyed\n";
    }
};

class Room{
    private :
       Chair* ptr;
    public:

    Room(Chair* x){
        this-> ptr = x;
        cout << "Room was created\n";
    }
    ~Room(){
        cout << "Room was destroyed\n";
    }
};
#endif