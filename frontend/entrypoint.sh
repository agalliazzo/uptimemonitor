#!/bin/sh

# Trova tutti i file JS nella directory dist
for file in /usr/share/nginx/html/main*.js;
do
  if [ -f "$file" ]; then
    echo "Sostituzione API_URL_PLACEHOLDER in $file con $API_URL"
    sed -i "s|API_URL_PLACEHOLDER|$API_URL|g" "$file"
  fi
done

# Esegui il comando originale (nginx)
exec "$@"
