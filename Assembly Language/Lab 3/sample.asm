.model small
.stack 100h

.data
    prompt db 'Enter a character: $'
    echo_msg db 0Dh, 0Ah, 'You typed: $'

.code
main proc
    mov ax, @data
    mov ds, ax

    ; Print prompt
    lea dx, prompt
    mov ah, 09h
    int 21h

    ; Read character from keyboard (stored in AL)
    mov ah, 01h
    int 21h
    mov bl, al          ; Save character to BL

    ; Print second message
    lea dx, echo_msg
    mov ah, 09h
    int 21h

    ; Print back the character stored in BL
    mov dl, bl
    mov ah, 02h
    int 21h

    ; Exit program
    mov ah, 4Ch
    xor al, al
    int 21h
main endp
end main