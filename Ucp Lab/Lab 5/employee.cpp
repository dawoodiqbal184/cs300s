// task1_employee.cpp
#include "employee.h"
#include <iostream>
#include <iomanip>

// Default constructor
Employee::Employee() {
    std::strcpy(employeeName, "Unknown");
    employeeID = 0;
    basicSalary = 0.0f;
    allowance = 0.0f;
    departmentCode = 'U';
}

// Fully parameterized constructor
Employee::Employee(const char* name, int id, float salary, float allow, char dept) {
    std::strncpy(employeeName, name, sizeof(employeeName)-1);
    employeeName[sizeof(employeeName)-1] = '\0';
    employeeID = id;
    basicSalary = salary;
    allowance = allow;
    departmentCode = dept;
}

// Constructor with default arguments (employeeID required)
Employee::Employee(int id, float salary, float allow, char dept) {
    std::strcpy(employeeName, "Unknown");
    employeeID = id;
    basicSalary = salary;
    allowance = allow;
    departmentCode = dept;
}

Employee::~Employee() {
    std::cout << "Destructor called for Employee ID: " << employeeID << "\n";
}

// Setters
void Employee::setEmployeeName(const char* name) {
    std::strncpy(employeeName, name, sizeof(employeeName)-1);
    employeeName[sizeof(employeeName)-1] = '\0';
}
void Employee::setEmployeeID(int id) { employeeID = id; }
void Employee::setBasicSalary(float salary) { basicSalary = salary; }
void Employee::setAllowance(float allow) { allowance = allow; }
void Employee::setDepartmentCode(char dept) { departmentCode = dept; }

// Getters
const char* Employee::getEmployeeName() const { return employeeName; }
int Employee::getEmployeeID() const { return employeeID; }
float Employee::getBasicSalary() const { return basicSalary; }
float Employee::getAllowance() const { return allowance; }
char Employee::getDepartmentCode() const { return departmentCode; }

// Calculations
float Employee::calculateGrossSalary() const { return basicSalary + allowance; }
float Employee::calculateAnnualSalary() const { return calculateGrossSalary() * 12; }

// Display
void Employee::displayEmployee() const {
    std::cout << "Employee Name: " << employeeName << "\n";
    std::cout << "ID: " << employeeID << "\n";
    std::cout << "Department: " << departmentCode << "\n";
    std::cout << std::fixed << std::setprecision(2);
    std::cout << "Basic Salary: " << basicSalary << "\n";
    std::cout << "Allowance: " << allowance << "\n";
    std::cout << "Gross Salary: " << calculateGrossSalary() << "\n";
    std::cout << "Annual Salary: " << calculateAnnualSalary() << "\n";
}
