// task5_course.cpp
#include "task5.h"
#include <iostream>
#include <iomanip>

// ----- Course implementation -----
Course::Course() : courseCode(nullptr), creditHours(0), studentIDs(nullptr), studentCount(0) {
    const char* src = "Not Assigned";
    size_t i = 0;
    for (; i < sizeof(courseTitle) - 1 && src[i] != '\0'; ++i) {
        courseTitle[i] = src[i];
    }
    courseTitle[i] = '\0';
}

Course::Course(const char* code, const char* title, int credits, const int* ids, int count)
    : creditHours(credits), studentCount(count) {
    // allocate and copy course code
    size_t len = 0;
    while (code[len] != '\0') ++len;
    courseCode = new char[len + 1];
    for (size_t i = 0; i <= len; ++i) {
        courseCode[i] = code[i];
    }
    // copy title (fixed array)
    size_t i = 0;
    for (; i < sizeof(courseTitle) - 1 && title[i] != '\0'; ++i) {
        courseTitle[i] = title[i];
    }
    courseTitle[i] = '\0';
    // allocate and copy student IDs
    studentIDs = new int[studentCount];
    for(int i = 0; i < studentCount; ++i) studentIDs[i] = ids[i];
}

Course::Course(const Course& other)
    : creditHours(other.creditHours), studentCount(other.studentCount) {
    // deep copy of course code
    if(other.courseCode) {
        size_t len = 0;
        while (other.courseCode[len] != '\0') ++len;
        courseCode = new char[len + 1];
        for (size_t i = 0; i <= len; ++i) {
            courseCode[i] = other.courseCode[i];
        }
    } else {
        courseCode = nullptr;
    }
    // copy title
    size_t i = 0;
    for (; i < sizeof(courseTitle) - 1 && other.courseTitle[i] != '\0'; ++i) {
        courseTitle[i] = other.courseTitle[i];
    }
    courseTitle[i] = '\0';
    // deep copy of student IDs
    if(other.studentIDs && studentCount > 0) {
        studentIDs = new int[studentCount];
        for(int i = 0; i < studentCount; ++i) studentIDs[i] = other.studentIDs[i];
    } else {
        studentIDs = nullptr;
    }
    std::cout << "Course copy ctor for " << (courseCode ? courseCode : "null") << std::endl;
}

Course::~Course() {
    delete[] courseCode;
    delete[] studentIDs;
    std::cout << "Course destroyed: " << (courseCode ? courseCode : "null") << std::endl;
}

void Course::setCourseTitle(const char* title) {
    size_t i = 0;
    for (; i < sizeof(courseTitle) - 1 && title[i] != '\0'; ++i) {
        courseTitle[i] = title[i];
    }
    courseTitle[i] = '\0';
}

void Course::setCreditHours(int hours) { creditHours = hours; }
int Course::getCreditHours() const { return creditHours; }

void Course::updateStudentID(int index, int newID) {
    if(index >= 0 && index < studentCount) studentIDs[index] = newID;
}

int Course::getStudentCount() const { return studentCount; }

void Course::displayCourse() const {
    std::cout << "Code:" << (courseCode ? courseCode : "null") << " | Title:" << courseTitle
              << " | Credits:" << creditHours << " | Students:" << studentCount << "\n";
    for(int i = 0; i < studentCount; ++i) {
        std::cout << "  ID " << i+1 << ": " << studentIDs[i] << "\n";
    }
}

void Course::displayAddresses() const {
    std::cout << "courseCode address: " << static_cast<const void*>(courseCode) << "\n";
    std::cout << "studentIDs address: " << static_cast<const void*>(studentIDs) << "\n";
}

// ----- Non‑member helper functions -----
void displayByValue(Course c) { // copy made
    std::cout << "[displayByValue] (copy)" << std::endl;
    c.displayCourse();
}

void displayByReference(Course& c) { // mutable reference
    std::cout << "[displayByReference] before modify" << std::endl;
    c.displayCourse();
    c.setCreditHours(c.getCreditHours() + 1);
    std::cout << "[displayByReference] after modify (creditHours+1)" << std::endl;
    c.displayCourse();
}

void displayByConstReference(const Course& c) {
    std::cout << "[displayByConstReference]" << std::endl;
    c.displayCourse();
    // c.setCreditHours(10); // illegal – commented
}

Course createCourse() {
    int ids[] = {101, 102, 103};
    Course c("CS101", "Intro to CS", 3, ids, 3);
    std::cout << "[createCourse] constructed course" << std::endl;
    c.displayCourse();
    return c; // RVO
}

Course& selectLargerCourse(Course& c1, Course& c2) {
    return (c1.getStudentCount() >= c2.getStudentCount()) ? c1 : c2;
}

const Course& selectSmallerCourse(const Course& c1, const Course& c2) {
    return (c1.getStudentCount() <= c2.getStudentCount()) ? c1 : c2;
}
