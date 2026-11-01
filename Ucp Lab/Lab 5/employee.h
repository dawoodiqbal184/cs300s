#pragma once
#include <iostream>
#include <cstring>

class Employee {
private:
    char employeeName[50];
    int employeeID;
    float basicSalary;
    float allowance;
    char departmentCode;
public:
    // Default constructor
    Employee();
    // Fully parameterized constructor
    Employee(const char* name, int id, float salary, float allow, char dept);
    // Constructor with default arguments (employeeID required)
    Employee(int id, float salary = 0.0f, float allow = 0.0f, char dept = 'U');
    // Destructor
    ~Employee();
    // Setters
    void setEmployeeName(const char* name);
    void setEmployeeID(int id);
    void setBasicSalary(float salary);
    void setAllowance(float allow);
    void setDepartmentCode(char dept);
    // Getters
    const char* getEmployeeName() const;
    int getEmployeeID() const;
    float getBasicSalary() const;
    float getAllowance() const;
    char getDepartmentCode() const;
    // Calculations
    float calculateGrossSalary() const;
    float calculateAnnualSalary() const;
    // Display
    void displayEmployee() const;
};
