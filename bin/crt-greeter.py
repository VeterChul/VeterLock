#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pwd
import os
from pathlib import Path
import glob
import json
import os
import sys
from datetime import datetime
import socket
import struct
import subprocess
import time
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter, NestedCompleter
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.styles import Style
from prompt_toolkit.formatted_text import HTML
import pam

# Функция для проверки пароля текущего пользователя
def check_password(password):
    # Получаем имя текущего пользователя из переменной окружения
    # pwd.getpwuid(os.getuid()).pw_name - еще один способ
    username = os.getlogin()

    # Создаем экземпляр PamAuthenticator
    p = pam.pam()

    # Пытаемся аутентифицироваться. Если пароль верный, authenticate() вернет True
    # ВАЖНО: Выполнение этой проверки требует определенных прав.
    # Ваш локер должен быть либо запущен от root, либо пользователь должен иметь права на PAM-аутентификацию.
    if p.authenticate(username, password, service="login"):
        return True
    else:
        # В случае ошибки можно посмотреть её причину через p.reason
        print(f"Ошибка авторизации: {p.reason}")
        return False


import threading

def play_key_sound(path):
    threading.Thread(target=lambda: subprocess.run(['mpg123', '-q', path]), daemon=True).start()

def get_prompt():
    """Создам промт для строки терминала"""
    now = datetime.now().strftime("%H:%M:%S")
    if mode:
        s = "p"
    else:
        s = "c"
    return HTML(f"[{now}] {BD["user"]}@{BD["cmd"]} {s}<blinking>></blinking> ")

# Создаём completer для командного режима
from prompt_toolkit.completion import WordCompleter, NestedCompleter
completer = NestedCompleter.from_nested_dict({
    'exit': None,
    'help': None,
    'poweroff' : None,
    'reboot' : None,
})


def repl():

    global BD, mode

    help_str = """
    === CRT Greeter - система входа в ретро-стиле ===

    Общий принцип работы:
    Вы находитесь в терминале с эффектом старого ЭЛТ-телевизора.
    Система ожидает от вас либо пароль, либо команду.

    Два режима работы:

    1. РЕЖИМ ВВОДА ПАРОЛЯ (по умолчанию)
    - Просто наберите ваш пароль и нажмите Enter.
    - Символы не отображаются (безопасно).
    - Если пароль правильный, запустится ваше окружение (Hyprland, Plasma и т.д.)
    - Чтобы переключиться в командный режим, нажмите : и Enter.

    2. КОМАНДНЫЙ РЕЖИМ (доступен после нажатия :)
    - Здесь вы можете выполнять команды для смены пользователя или окружения.
    - Ввод виден, работает история команд (стрелки вверх/вниз).
    - Работает автодополнение по клавише Tab.
    - Для возврата к вводу пароля наберите exit

    Доступные команды:

    changeuser <имя>   - сменить пользователя для входа.
                            Нажмите Tab после пробела, чтобы увидеть список доступных пользователей.

    changede <имя>     - сменить графическое окружение (DE/WM).
                            Нажмите Tab после пробела для выбора из установленных окружений.

    exit               - выйти из командного режима и переключиться обратно к вводу пароля.

    help               - показать эту справку.

    Пример использования:
    ```
        [14:05:23] veter@Hyprland p> 
        [14:05:23] veter@Hyprland c> changeuser alex
        [14:05:25] alex@Hyprland c> changede plasma
        [14:05:28] alex@Plasma c> exit
        [14:05:32] alex@Plasma p> ******** 
    ```

    Примечания:
    - Пароль никогда не сохраняется в истории команд.
    - Автодополнение и история доступны только в командном режиме.
    - Список пользователей и окружений определяется автоматически из вашей системы.
    """


    custom_style = Style([
        ('blinking', 'blink'),
    ])


    # Создаём сессию для пароля (скрытый ввод, без истории)
    # Для этого используем PromptSession с is_password=True
    password_session = PromptSession(
        is_password=True,
        style=custom_style,
        # истории НЕТ, чтобы пароль не сохранялся
    )

    cmd_session = PromptSession(
        completer=completer,
        history=FileHistory('/tmp/crt-greeter-history'),
        style=custom_style,
        auto_suggest=AutoSuggestFromHistory(),
    )
    #old_mode = mode
    while True:
        try:
            #if mode != old_mode:
                if mode:
                    user_input_1 = password_session.prompt(get_prompt)
                else:    
                    user_input_1 = cmd_session.prompt(get_prompt)
                #old_mode = mode
                
        except (KeyboardInterrupt, EOFError):
            continue
        
        user_input = user_input_1.strip()
            
        if user_input == "":
            play_key_sound('/opt/VeterDM/share/crt-greeter/tap.mp3')  
        elif user_input == ":" and mode:
            play_key_sound('/opt/VeterDM/share/crt-greeter/tap.mp3')  
            mode = False
        elif mode:
            # В режиме пароля считаем, что пользователь ввёл пароль
            password = user_input
            if authenticate_and_start_session(BD["user"], password, BD["cmd_exec"]):
                save_state(BD)
                os.system('mpg123 -q -f 32768 /opt/VeterDM/share/crt-greeter/poweroff.mp3')  
                sys.exit(0)
            else:
                play_key_sound('/opt/VeterDM/share/crt-greeter/tap.mp3')  
                print("Ошибка входа")
                continue
        elif not(mode):
            play_key_sound('/opt/VeterDM/share/crt-greeter/tap.mp3')  
            list_user_input = user_input.split(" ")

            match list_user_input[0]:
                case "exit":
                    mode = True
                    continue
                case "q":
                    if test_flag:
                        exit()
                case "help":
                    print(help_str)
                case "changede":
                    list_user_input_ar = " ".join(list_user_input[1:])
                    if list_user_input_ar in DE_dict:
                        BD["cmd"] = list_user_input_ar
                        BD["cmd_exec"] = DE_dict[BD["cmd"]]
                        print(f"DE сменина на {BD["cmd"]}")
                    else:
                        print("Неправильный аргумент")
                case "changeuser":
                    if len(list_user_input) == 2:
                        BD["user"] = list_user_input[1]
                        print(f"Пользователь сменен на {BD["user"]}")
                    else:
                        print("SyntaxError ")
                case "poweroff":
                    os.system("poweroff")
                case "reboot":
                    os.system("reboot")
                case _:
                    print(f"Неизвестная команда: {user_input}")

if __name__ == "__main__":
    
    mode = True
    test_flag = 0
    
    BD = load_state()
    
    if BD == None:
        BD = {
            "user" : users_list[0],
            "cmd" : DE_json[0]["name"],
            "cmd_exec" : DE_dict[DE_json[0]["name"]],
        }
    
    #set_initial_volume()
    play_key_sound("/opt/VeterDM/share/crt-greeter/poweron.mp3")

    hello = """
    Для получания справки пропиши:
        
    : + Enter
    help + Enter
    """

    print(hello)

    try:
        repl()
    except (KeyboardInterrupt, EOFError):
        print("Ошибка 1")
    
    
   