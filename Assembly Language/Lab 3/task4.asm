.model samll
.stack 100h

.data 
    n1 db 2
    n2 db 3
    n3 db 4
    total db ?

.code 
main proc
    mov ax , @data
    mov ds , ax
    
    mov al , [n1]
    add al , [n2]
    add al , [n3]
    mov total , al
    
    mov ax , 4c00h  
    int 021h
    
main endp
end main


