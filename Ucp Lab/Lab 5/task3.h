// task3_bankaccount.h
#pragma once
#include <iostream>

class BankAccount {
private:
    char accountHolder[50];
    int accountNumber;
    double balance;
    char accountType; // 'S' Savings or 'C' Checking
public:
    BankAccount();
    BankAccount(const char* holder, int number, double bal, char type);
    BankAccount(const BankAccount& other);
    ~BankAccount();
    void setAccountHolder(const char* holder);
    const char* getAccountHolder() const;
    void setAccountNumber(int number);
    int getAccountNumber() const;
    void setBalance(double bal);
    double getBalance() const;
    void setAccountType(char type);
    char getAccountType() const;
    void deposit(double amount);
    void withdraw(double amount);
    void displayAccount() const;
};

// Helper functions for the task
void processAccount(BankAccount account);
void updateAccount(BankAccount& account);
void inspectAccount(const BankAccount& account);
BankAccount createAccount();
BankAccount& selectAccount(BankAccount& a1, BankAccount& a2);
const BankAccount& viewAccount(const BankAccount& a1, const BankAccount& a2);
