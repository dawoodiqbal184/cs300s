// task5_course.h
#pragma once
#include <iostream>
#include <cstring>

class Course {
private:
    char* courseCode;    // dynamic
    char courseTitle[50];
    int creditHours;
    int* studentIDs;     // dynamic array of IDs
    int studentCount;
public:
    Course();
    Course(const char* code, const char* title, int credits, const int* ids, int count);
    Course(const Course& other);
    ~Course();
    void setCourseTitle(const char* title);
    void setCreditHours(int hours);
    int getCreditHours() const;
    void updateStudentID(int index, int newID);
    int getStudentCount() const;
    void displayCourse() const;
    const char* getCourseCode() const { return courseCode; }
    const int* getStudentIDs() const { return studentIDs; }
    void displayAddresses() const;
};

// Non‑member helper functions
void displayByValue(Course c);               // copy
void displayByReference(Course& c);          // mutable reference
void displayByConstReference(const Course& c); // const reference
Course createCourse();
Course& selectLargerCourse(Course& c1, Course& c2);
const Course& selectSmallerCourse(const Course& c1, const Course& c2);
