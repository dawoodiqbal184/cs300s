// task4_main.cpp
#include "task4.h"
#include <iostream>

int main() {
    std::cout << "--- Task 4: Inventory System Demo ---\n";

    // Fixed‑size product
    BasicProduct p1(1, "Widget", 19.99f, 10);
    BasicProduct p2 = p1; // member‑wise copy (shallow, but safe because no pointers)
    p1.setPrice(24.99f);
    p1.setQuantity(5);
    std::cout << "Original after modification:" << std::endl;
    p1.display();
    std::cout << "Copy (should reflect original values):" << std::endl;
    p2.display();

    // Dynamic product
    int stockArr[] = {100, 200, 150};
    DynamicProduct dp1(101, "Gadget", 49.99f, stockArr, 3);
    DynamicProduct dp2 = dp1; // deep copy via copy constructor
    dp1.setPrice(59.99f);
    dp1.setStock(0, 80);
    std::cout << "\nDynamic original after changes:" << std::endl;
    dp1.display();
    std::cout << "Dynamic copy (unchanged):" << std::endl;
    dp2.display();
    std::cout << "\nAddress verification (should differ):" << std::endl;
    dp1.displayAddresses();
    dp2.displayAddresses();
    return 0;
}
