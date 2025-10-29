#!/bin/bash

LOG_FILE="./static_access.log"
TARGET_LOG="./src/backend/logs/access.log"  

> "$TARGET_LOG"

while IFS= read -r line
do
  echo "$line" >> "$TARGET_LOG"
  sleep 0.1  
done < "$LOG_FILE"
