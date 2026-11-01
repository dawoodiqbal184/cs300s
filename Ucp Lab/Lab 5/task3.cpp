// task3_bankaccount.cpp
#include "task3.h"
#include <iostream>
#include <iomanip>

// ----- BankAccount -----
BankAccount::BankAccount() {
    for (size_t i = 0; i < sizeof(accountHolder); ++i) accountHolder[i] = '\0';
    accountNumber = 0;
    balance = 0.0;
    accountType = 'S';
}

BankAccount::BankAccount(const char* holder, int number, double bal, char type)
    : accountNumber(number), balance(bal), accountType(type) {
    size_t i = 0;
    for (; i < sizeof(accountHolder) - 1 && holder[i] != '\0'; ++i) accountHolder[i] = holder[i];
    accountHolder[i] = '\0';
}

BankAccount::BankAccount(const BankAccount& other)
    : accountNumber(other.accountNumber), balance(other.balance), accountType(other.accountType) {
    size_t i = 0;
    for (; i < sizeof(accountHolder) - 1 && other.accountHolder[i] != '\0'; ++i) accountHolder[i] = other.accountHolder[i];
    accountHolder[i] = '\0';
    std::cout << "BankAccount copy constructor called for acc " << accountNumber << std::endl;
}

BankAccount::~BankAccount() {
    std::cout << "BankAccount destructor for acc " << accountNumber << std::endl;
}

void BankAccount::setAccountHolder(const char* holder) {
    size_t i = 0;
    for (; i < sizeof(accountHolder) - 1 && holder[i] != '\0'; ++i) accountHolder[i] = holder[i];
    accountHolder[i] = '\0';
}

const char* BankAccount::getAccountHolder() const { return accountHolder; }
void BankAccount::setAccountNumber(int number) { accountNumber = number; }
int BankAccount::getAccountNumber() const { return accountNumber; }
void BankAccount::setBalance(double bal) { balance = bal; }
double BankAccount::getBalance() const { return balance; }
void BankAccount::setAccountType(char type) { accountType = type; }
char BankAccount::getAccountType() const { return accountType; }
void BankAccount::deposit(double amount) { balance += amount; }
void BankAccount::withdraw(double amount) { if (amount <= balance) balance -= amount; }

void BankAccount::displayAccount() const {
    std::cout << "Holder: " << accountHolder << " | Acc#: " << accountNumber
              << " | Type: " << accountType << " | Balance: " << balance << "\n";
}

// ----- Helper functions -----
void processAccount(BankAccount account) { // pass by value
    std::cout << "[processAccount] Received copy of account:" << std::endl;
    account.displayAccount();
    account.deposit(1000.0);
    std::cout << "[processAccount] After deposit of 1000 (on copy):" << std::endl;
    account.displayAccount();
    // original untouched
}

void updateAccount(BankAccount& account) { // pass by reference
    std::cout << "[updateAccount] Before deposit of 2000:" << std::endl;
    account.displayAccount();
    account.deposit(2000.0);
    std::cout << "[updateAccount] After deposit:" << std::endl;
    account.displayAccount();
}

void inspectAccount(const BankAccount& account) { // const reference
    std::cout << "[inspectAccount] Viewing (const) account:" << std::endl;
    account.displayAccount();
    // account.deposit(500); // illegal – commented
}

BankAccount createAccount() {
    BankAccount acc("John Doe", 12345, 5000.0, 'S');
    std::cout << "[createAccount] Constructed account:" << std::endl;
    acc.displayAccount();
    return acc; // return by value (RVO)
}

BankAccount& selectAccount(BankAccount& a1, BankAccount& a2) {
    return (a1.getBalance() >= a2.getBalance()) ? a1 : a2; // return reference to richer
}

const BankAccount& viewAccount(const BankAccount& a1, const BankAccount& a2) {
    return (a1.getBalance() <= a2.getBalance()) ? a1 : a2; // const ref to poorer
}
