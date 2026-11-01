// task1_main.cpp
#include "employee.h"
#include <iostream>

int main() {
    std::cout << "--- Task 1: Employee Management Demo ---\n";
    Employee e1; // default
    e1.displayEmployee();
    std::cout << "\n";
    Employee e2("Alice", 1001, 2500.0f, 500.0f, 'A');
    e2.displayEmployee();
    std::cout << "\n";
    Employee e3(1002); // constructor with defaults
    e3.displayEmployee();
    std::cout << "\n";
    Employee e4(1003, 3000.0f, 400.0f, 'B');
    e4.displayEmployee();
    std::cout << "\n";
    // modify via setters
    e4.setEmployeeName("Bob");
    e4.setBasicSalary(3200.0f);
    e4.displayEmployee();
    // nested scope to show destructor
    {
        std::cout << "Entering nested block...\n";
        Employee nested("Temp", 9999, 0.0f, 0.0f, 'T');
        nested.displayEmployee();
        std::cout << "Leaving nested block...\n";
    }
    std::cout << "Back to outer scope after nested block.\n";
    return 0;
}
