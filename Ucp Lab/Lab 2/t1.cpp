// L1F25BSCS0994

#include <iostream>
using namespace std;

void highest( int ** , int , int );
void input( int ** , int , int );
void lowest( int ** , int , int );
void calSum(int **array , int cols , int rows);
int ** create(int rows , int cols);
float average(int **array , int rows , int cols);
int Sum(int **array , int cols , int row);
void output(int **array , int rows , int cols);

int main(){
    int rows , cols ;
    cout << "Enter the numbers of students and subjects respectively : ";
    cin >> rows >> cols;
    
    // Create matrix with an extra column for the sum
    int **array = create((rows) , (cols + 1));
    input(array , rows , cols);
    int choice = 6 ;
    
    calSum(array , cols , rows);
    highest(array, rows, cols);
    lowest(array, rows, cols);
    cout << endl;
    cout << average(array , rows , cols) << endl;
    
    while(choice != 0){
        cout << "Press 0 to exit \n";
        cout << "Enter the subject # : ";
        cin >> choice;
        
        if (choice == 0) {
            break;
        }
        
        choice--;
        highest(array, rows, choice);
        lowest(array, rows, choice);
    }
    
    output(array , rows , cols);
    
    // Freeing dynamically allocated memory
    for(int i = 0; i < rows; i++){
        delete[] array[i];
    }
    delete[] array;

    return 0;
}

void highest(int **array, int rows, int col) {
    int max = array[0][col];
    for (int i = 1; i < rows; i++) {
        if (array[i][col] > max) {
            max = array[i][col];
        }
    }
    cout << "The highest marks are: " << max << endl;
}

void input(int **array , int rows , int cols){
    for (int i = 0 ; i < rows ; i++){
        for (int j = 0 ; j < cols ; j++){
            cout << "Enter marks for student "<<i + 1 << " subject # "<< j + 1 << " : ";
            cin >> array[i][j];
        }
    }
}

void lowest(int **array, int rows, int col) {
    int min = array[0][col];
    for (int i = 1; i < rows; i++) {
        if (array[i][col] < min) {
            min = array[i][col];
        }
    }
    cout << "The lowest marks are: " << min << endl;
}

void calSum(int **array , int cols , int rows){
    for (int i = 0 ; i < rows ; i++){
        int sum = 0;
        for(int j = 0 ; j < cols ; j++){
            sum += array[i][j];
        }
        array[i][cols] = sum;
    }
}

int ** create(int rows , int cols){
    int **array = new int*[rows];
    for(int i = 0 ; i < rows ; i++){
        array[i] = new int[cols];
    }
    return array;
}

void output(int **array , int rows , int cols){
    for (int i = 0 ; i < rows ; i++){
        // Loop runs up to <= cols to print the calculated sum at the end
        for (int j = 0 ; j <= cols ; j++){
            cout << array[i][j] << "\t";
        }
        cout << endl;
    }
}

float average(int **array , int rows , int cols){
    int sub;
    cout << "Enter the subject number: ";
    cin >> sub;
    sub--; 
    int sum = 0;
    for (int i = 0; i < rows; i++){
        sum += array[i][sub];
    }
    return (float)sum / rows;
}

int Sum(int **array , int cols , int row){
    int sum = 0;
    for(int i = 0 ; i < cols ; i++){
        sum += array[row][i];
    }
    return sum;
}