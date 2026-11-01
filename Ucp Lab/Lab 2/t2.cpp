// L1F25BSCS0994

#include <iostream>
using namespace std;

int ** create(int &rows , int &cols);
void input( int ** , int , int );


int ** create(int &rows , int &cols){
    cout << "Enter the number of departments : ";
    cin >> rows;
    int **array = new int*[rows];
    for(int i = 0 ; i < rows ; i++ ){
        cout << "Give the number of students in this department : ";
        cin >> cols;
        array[i] = new int[cols];
        for(int k = 0 ; k < cols ; k++){
            cout <<"Enter the marks of student # "<< k + 1 <<" : ";
            cin >>array[i][k];
        }
    }

    return array;
}
