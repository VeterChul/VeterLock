#!/bin/bash
# Цветной вывод
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}=== Установка кастомного greeter (CRT Greeter) ===${NC}"

# 1. Установка пакетов
sudo pacman -S python-pam 


