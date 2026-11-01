.model small 
.stack 100h

.data 
    p db 9
    q db 4 
    diff db ?
    
.code 
main proc
    mov ax , @data
    mov ds , ax
    
    mov al , [p]
    sub al , [q]
    mov diff , al 
    mov ax , 4c00h
    int 021h
main endp
end main
    
    



