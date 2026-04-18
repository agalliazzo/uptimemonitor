#!/bin/sh

# Directory dove si trovano i file compilati
HTML_DIR="/usr/share/nginx/html"

# Trova tutti i file JS nella directory (anche sottocartelle)
echo "Ricerca file JS in $HTML_DIR..."
# Utilizziamo grep per trovare i file che contengono il placeholder in modo da essere sicuri di dove agire
FILES=$(grep -l "API_URL_PLACEHOLDER" $HTML_DIR/*.js)

if [ -z "$FILES" ]; then
    echo "ATTENZIONE: Nessun file contenente API_URL_PLACEHOLDER trovato."
    # Proviamo a cercare in tutta la cartella se la struttura è diversa
    FILES=$(find $HTML_DIR -name "*.js" -exec grep -l "API_URL_PLACEHOLDER" {} +)
fi

for file in $FILES;
do
    echo "Sostituzione API_URL_PLACEHOLDER in $file con $API_URL"
    sed -i "s|API_URL_PLACEHOLDER|$API_URL|g" "$file"
done

# Esegui il comando originale (nginx)
exec "$@"
