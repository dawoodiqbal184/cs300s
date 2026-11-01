// task3_main.cpp
#include "task3.h"
#include <iostream>

int main() {
    std::cout << "--- Task 3: Banking Transaction Demo ---\n";
    // Create two accounts
    BankAccount acc1("Alice", 1111, 5000.0, 'S');
    BankAccount acc2("Bob", 2222, 3000.0, 'C');

    // Pass by value
    processAccount(acc1);
    std::cout << "After processAccount, original balance: " << acc1.getBalance() << "\n";

    // Pass by reference
    updateAccount(acc2);
    std::cout << "After updateAccount, balance: " << acc2.getBalance() << "\n";

    // Const reference
    inspectAccount(acc1);

    // Return by value
    BankAccount acc3 = createAccount();

    // Return by reference (richer account)
    BankAccount& richer = selectAccount(acc1, acc2);
    std::cout << "Richer account before deposit via reference:" << std::endl;
    richer.displayAccount();
    richer.deposit(500.0);
    std::cout << "After depositing 500 via reference:" << std::endl;
    richer.displayAccount();

    // Const reference view (poorer account)
    const BankAccount& poorer = viewAccount(acc1, acc2);
    std::cout << "Poorest account (const view):" << std::endl;
    poorer.displayAccount();
    // poorer.deposit(100); // illegal – commented
    return 0;
}
