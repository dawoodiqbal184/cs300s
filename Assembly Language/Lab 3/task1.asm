.model small  
.stack 100h

.data 
    a   db 12 
    b   db 8
    res db ? 

.code  
main proc
    mov ax, @data
    mov ds, ax

    mov al, [a]
    add al, [b]
    mov res, al 

    mov ax, 4c00h   ; Function 4Ch: Exit to DOS
    int 21h
main endp
end main