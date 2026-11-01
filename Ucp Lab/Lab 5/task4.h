// task4_inventory.h
#pragma once
#include <iostream>
#include <cstring>

// ----- Fixed‑size product -----
class BasicProduct {
private:
    int productID;
    char productName[30];
    float price;
    int quantity;
public:
    BasicProduct();
    BasicProduct(int id, const char* name, float priceVal, int qty);
    void setProductID(int id);
    void setProductName(const char* name);
    void setPrice(float p);
    void setQuantity(int q);
    int getProductID() const;
    const char* getProductName() const;
    float getPrice() const;
    int getQuantity() const;
    void display() const;
};

// ----- Dynamic product (uses heap) -----
class DynamicProduct {
private:
    int productID;
    char* productName;        // allocated on heap
    float price;
    int* stock;               // array per warehouse, heap allocated
    int warehouseCount;
public:
    DynamicProduct();
    DynamicProduct(int id, const char* name, float priceVal, const int* stockArray, int wc);
    DynamicProduct(const DynamicProduct& other);
    ~DynamicProduct();
    void setProductID(int id);
    void setProductName(const char* name);
    void setPrice(float p);
    void setStock(int index, int val);
    int getProductID() const;
    const char* getProductName() const;
    float getPrice() const;
    int getStock(int index) const;
    int getWarehouseCount() const;
    void display() const;
    void displayAddresses() const;
};
