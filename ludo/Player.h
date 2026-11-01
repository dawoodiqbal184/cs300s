#ifndef PLAYER_H
#define PLAYER_H
#pragma once


#include <iostream>
using namespace std;
#include "Peice.h"
enum class Colour {RED , GREEN , BLUE , YELLOW};
enum class playerStatus {WON , LOOSE , PLAYING};
class Player{
    private:
        Peice peices[4];
        int currentPeices;
        Colour colour;
        int* diceNumbers;
        Status status;
    public:
        Peice unlockPeice(int peiceNumber);
        void move(int peiceNumber);
        int* rollDice();
        void positions();
        int peiceDecider(int currentPeices);
        void kill(int position , int numbers);
        void playTurn(int* dice);
    Player(Colour colour){
        currentPeices = 0;
        this->colour = colour;
        std::cout << "Player constructed"<<endl;
    }
    Player(){}
};
#endif