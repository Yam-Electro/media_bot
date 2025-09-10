#!/bin/bash

URL="https://www.duckdns.org/update?domains=supermegadownloader&token=233919d4-43f2-43a3-9228-3aaa30c4c645&ip="

# Логируем дату и ответ
echo "$(date '+%Y-%m-%d %H:%M:%S') - $(curl -ks $URL)" >> /var/log/duckdns.log

