// task4_inventory.cpp
#include "task4.h"
#include <iostream>
#include <iomanip>

// ----- BasicProduct implementation -----
BasicProduct::BasicProduct() : productID(0), price(0.0f), quantity(0) {
    for (size_t i = 0; i < sizeof(productName); ++i) productName[i] = '\0';
}

BasicProduct::BasicProduct(int id, const char* name, float priceVal, int qty)
    : productID(id), price(priceVal), quantity(qty) {
    size_t i = 0;
    for (; i < sizeof(productName)-1 && name[i] != '\0'; ++i) productName[i] = name[i];
    productName[i] = '\0';
}

void BasicProduct::setProductID(int id) { productID = id; }
void BasicProduct::setProductName(const char* name) {
    size_t i = 0;
    for (; i < sizeof(productName)-1 && name[i] != '\0'; ++i) productName[i] = name[i];
    productName[i] = '\0';
}
void BasicProduct::setPrice(float p) { price = p; }
void BasicProduct::setQuantity(int q) { quantity = q; }
int BasicProduct::getProductID() const { return productID; }
const char* BasicProduct::getProductName() const { return productName; }
float BasicProduct::getPrice() const { return price; }
int BasicProduct::getQuantity() const { return quantity; }
void BasicProduct::display() const {
    std::cout << "ID:" << productID << " Name:" << productName << " Price:" << price << " Qty:" << quantity << "\n";
}

// ----- DynamicProduct implementation -----
DynamicProduct::DynamicProduct() : productID(0), productName(nullptr), price(0.0f), stock(nullptr), warehouseCount(0) {}

DynamicProduct::DynamicProduct(int id, const char* name, float priceVal, const int* stockArray, int wc)
    : productID(id), price(priceVal), warehouseCount(wc) {
    size_t len = 0;
    while (name[len] != '\0') ++len;
    productName = new char[len + 1];
    for (size_t i = 0; i <= len; ++i) productName[i] = name[i];
    stock = new int[warehouseCount];
    for(int i = 0; i < warehouseCount; ++i) stock[i] = stockArray[i];
}

DynamicProduct::DynamicProduct(const DynamicProduct& other)
    : productID(other.productID), price(other.price), warehouseCount(other.warehouseCount) {
    size_t len = 0;
    while (other.productName[len] != '\0') ++len;
    productName = new char[len + 1];
    for (size_t i = 0; i <= len; ++i) productName[i] = other.productName[i];
    stock = new int[warehouseCount];
    for(int i = 0; i < warehouseCount; ++i) stock[i] = other.stock[i];
    std::cout << "DynamicProduct copy ctor for " << productName << std::endl;
}

DynamicProduct::~DynamicProduct() {
    delete[] productName;
    delete[] stock;
    std::cout << "DynamicProduct destroyed" << std::endl;
}

void DynamicProduct::setProductID(int id) { productID = id; }
void DynamicProduct::setProductName(const char* name) {
    delete[] productName;
    size_t len = 0;
    while (name[len] != '\0') ++len;
    productName = new char[len + 1];
    for (size_t i = 0; i <= len; ++i) productName[i] = name[i];
}
void DynamicProduct::setPrice(float p) { price = p; }
void DynamicProduct::setStock(int index, int val) {
    if(index >= 0 && index < warehouseCount) stock[index] = val;
}
int DynamicProduct::getProductID() const { return productID; }
const char* DynamicProduct::getProductName() const { return productName; }
float DynamicProduct::getPrice() const { return price; }
int DynamicProduct::getStock(int index) const {
    return (index >= 0 && index < warehouseCount) ? stock[index] : 0;
}
int DynamicProduct::getWarehouseCount() const { return warehouseCount; }
void DynamicProduct::display() const {
    std::cout << "ID:" << productID << " Name:" << productName << " Price:" << price << "\n";
    for(int i = 0; i < warehouseCount; ++i) {
        std::cout << "  Warehouse " << i+1 << " Stock:" << stock[i] << "\n";
    }
}
void DynamicProduct::displayAddresses() const {
    std::cout << "productName address: " << static_cast<const void*>(productName) << "\n";
    std::cout << "stock address: " << static_cast<const void*>(stock) << "\n";
}
