# Stage 1: Build the Angular application
FROM node:20-slim AS build

WORKDIR /app

# Copia i file di configurazione e installa le dipendenze
COPY package.json package-lock.json ./
RUN npm install

# Copia il codice e builda l'applicazione
COPY . .
RUN npm run build

# Stage 2: Serve the application with Nginx
FROM nginx:alpine

# Copia i file buildati dalla directory dist (Angular 17+ usa dist/frontend/browser)
COPY --from=build /app/dist/frontend/browser /usr/share/nginx/html

# Script per la sostituzione delle variabili d'ambiente a runtime
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]
