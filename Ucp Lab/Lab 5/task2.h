// task2_studentrecord.h
#pragma once
#include <iostream>
#include <cstring>

class StudentRecord {
private:
    char* studentName;
    int rollNumber;
    float* marks;
    int courseCount;
public:
    StudentRecord();
    StudentRecord(const char* name, int roll, int count, const float* markArray);
    StudentRecord(const StudentRecord& other);
    ~StudentRecord();
    void setStudentName(const char* name);
    void setMarks(int index, float value);
    float getMarks(int index) const;
    float calculateAverage() const;
    void displayRecord() const;
    const char* getName() const { return studentName; }
    const float* getMarksPtr() const { return marks; }
    int getCourseCount() const { return courseCount; }
};
