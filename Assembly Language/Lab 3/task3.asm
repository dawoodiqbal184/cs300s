.model small
.stack 100h
.data 
    num db 7
    
.code 
main proc
    mov ax , @data
    mov ds , ax
    
    mov al , [num]
    inc al
    mov num , al
    
    mov ax , 4c00h
    int 021h
main endp
end main


