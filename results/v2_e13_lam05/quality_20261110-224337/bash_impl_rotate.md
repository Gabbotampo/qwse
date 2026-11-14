```bash
#!/bin/bash

# Check if arguments are provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <DIR> <N>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if N is 0 to delete all logs
if [ "$N" -eq 0 ]; then
    rm -f "$DIR"/*.log
    echo "Deleted all .log files in $DIR"
    exit 0
fi

# Get list of .log files in DIR (not recursive)
log_files=("$DIR"/*.log)

# Check if there are any .log files
if [ ${#log_files[@]} -eq 0 ]; then
    echo "No .log files found in $DIR"
    exit 0
fi

# Sort files by modification time (newest first)
sorted_files=($(ls -la "$DIR"/*.log | sort -k6 -nr | awk '{print $9}'))

# Keep only the N most recent files
if [ ${#sorted_files[@]} -gt "$N" ]; then
    files_to_delete=("${sorted_files[@]:$N}")
    
    # Delete the old files
    for file in "${files_to_delete[@]}"; do
        rm -f "$DIR"/"$file"
    done
    
    echo "Deleted $((${#files_to_delete[@]})) old .log files in $DIR"
else
    echo "Keeping all $((${#sorted_files[@]})) .log files in $DIR"
fi
```