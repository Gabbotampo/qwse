    #!/usr/bin/env bash
    # Usage: backup.sh SRC_DIR DEST_DIR
    src=$1
    dest=$2
    for f in $(ls $src/*.txt); do
        name=$(basename $f)
        cp $f $dest/$name.bak
    done
    