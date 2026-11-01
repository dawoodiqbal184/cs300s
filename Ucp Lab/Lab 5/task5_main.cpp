// task5_main.cpp
#include "task5.h"
#include <iostream>

int main() {
    std::cout << "--- Task 5: Course Registration Demo ---\n";

    // Create two courses
    int ids1[] = {1001, 1002, 1003};
    Course c1("CS101", "Intro to CS", 3, ids1, 3);

    int ids2[] = {2001, 2002};
    Course c2("CS102", "Data Structures", 4, ids2, 2);

    // Deep copy of first course
    Course cCopy = c1;
    // Modify original student IDs
    c1.updateStudentID(0, 9999);
    std::cout << "\nOriginal after ID change:" << std::endl;
    c1.displayCourse();
    std::cout << "Copy (should be unchanged):" << std::endl;
    cCopy.displayCourse();

    // Pass functions
    std::cout << "\nCalling displayByValue (copy):" << std::endl;
    displayByValue(c1);
    std::cout << "Calling displayByReference (modifies):" << std::endl;
    displayByReference(c2);
    std::cout << "Calling displayByConstReference:" << std::endl;
    displayByConstReference(c1);

    // Function returning by value
    Course c3 = createCourse();
    std::cout << "\nCreated course via createCourse():" << std::endl;
    c3.displayCourse();

    // Select larger (by student count) and modify
    Course& larger = selectLargerCourse(c1, c2);
    larger.setCreditHours(larger.getCreditHours() + 1);
    std::cout << "\nLarger course after credit hour increment:" << std::endl;
    larger.displayCourse();

    // Const view of smaller
    const Course& smaller = selectSmallerCourse(c1, c2);
    std::cout << "\nSmaller course (const view):" << std::endl;
    smaller.displayCourse();

    // Nested scope demo
    {
        std::cout << "\nEntering nested scope for a temporary Course..." << std::endl;
        Course nested("CS999", "Temp", 1, ids1, 3);
        nested.displayCourse();
        std::cout << "Leaving nested scope..." << std::endl;
    }

    // Dynamic allocation demo
    Course* dyn = new Course("CS777", "Dynamic", 2, ids2, 2);
    std::cout << "\nDynamically allocated course:" << std::endl;
    dyn->displayCourse();
    delete dyn;

    return 0;
}
