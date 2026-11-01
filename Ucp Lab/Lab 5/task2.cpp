// task2_studentrecord.cpp
#include "task2.h"
#include <iostream>
#include <iomanip>

StudentRecord::StudentRecord() : studentName(nullptr), rollNumber(0), marks(nullptr), courseCount(0) {}

StudentRecord::StudentRecord(const char* name, int roll, int count, const float* markArray)
    : rollNumber(roll), courseCount(count) {
    studentName = new char[std::strlen(name) + 1];
    std::strcpy(studentName, name);
    marks = new float[courseCount];
    for(int i = 0; i < courseCount; ++i) marks[i] = markArray[i];
}

StudentRecord::StudentRecord(const StudentRecord& other)
    : rollNumber(other.rollNumber), courseCount(other.courseCount) {
    if(other.studentName) {
        studentName = new char[std::strlen(other.studentName) + 1];
        std::strcpy(studentName, other.studentName);
    } else studentName = nullptr;
    if(other.marks) {
        marks = new float[courseCount];
        for(int i = 0; i < courseCount; ++i) marks[i] = other.marks[i];
    } else marks = nullptr;
}

StudentRecord::~StudentRecord() {
    delete[] studentName;
    delete[] marks;
    std::cout << "StudentRecord destroyed: " << (studentName ? studentName : "null") << std::endl;
}

void StudentRecord::setStudentName(const char* name) {
    delete[] studentName;
    studentName = new char[std::strlen(name) + 1];
    std::strcpy(studentName, name);
}

void StudentRecord::setMarks(int index, float value) {
    if(index >= 0 && index < courseCount) marks[index] = value;
}

float StudentRecord::getMarks(int index) const {
    if(index >= 0 && index < courseCount) return marks[index];
    return 0.0f;
}

float StudentRecord::calculateAverage() const {
    if(courseCount == 0) return 0.0f;
    float sum = 0.0f;
    for(int i = 0; i < courseCount; ++i) sum += marks[i];
    return sum / courseCount;
}

void StudentRecord::displayRecord() const {
    std::cout << "Student Name: " << (studentName ? studentName : "null") << "\n";
    std::cout << "Roll No: " << rollNumber << "\n";
    std::cout << "Courses: " << courseCount << "\n";
    for(int i = 0; i < courseCount; ++i)
        std::cout << "  Course " << i+1 << " Mark: " << marks[i] << "\n";
    std::cout << std::fixed << std::setprecision(2);
    std::cout << "Average: " << calculateAverage() << "\n";
}
