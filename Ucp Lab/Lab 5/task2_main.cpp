// task2_main.cpp
#include "task2.h"
#include <iostream>

int main() {
    std::cout << "--- Task 2: Student Academic Record Demo ---\n";
    float marks[] = {85.5f, 90.0f, 78.0f, 92.0f};
    StudentRecord s1("John Doe", 123, 4, marks);
    s1.displayRecord();
    std::cout << "\n";
    // copy using copy constructor
    StudentRecord s2 = s1;
    s2.displayRecord();
    std::cout << "\n";
    // modify original
    s1.setStudentName("John Smith");
    s1.setMarks(0, 60.0f);
    std::cout << "After modifications to original:\n";
    s1.displayRecord();
    s2.displayRecord(); // copy unchanged
    // modify copy
    s2.setMarks(1, 100.0f);
    std::cout << "After modifying copy:\n";
    s1.displayRecord();
    s2.displayRecord();
    // address verification
    std::cout << "Original name address: " << static_cast<const void*>(s1.getName()) << "\n";
    std::cout << "Copy name address: " << static_cast<const void*>(s2.getName()) << "\n";
    std::cout << "Original marks address: " << static_cast<const void*>(s1.getMarksPtr()) << "\n";
    std::cout << "Copy marks address: " << static_cast<const void*>(s2.getMarksPtr()) << "\n";
    // dynamic allocation test
    StudentRecord* dyn = new StudentRecord("Dyn", 777, 2, marks);
    delete dyn;
    return 0;
}
