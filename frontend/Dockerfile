# Build de production de l'interface. En développement, le frontend tourne HORS Docker
# (npm run dev) ; ce fichier sert au futur déploiement et n'est pas dans docker-compose.yml.
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
