FROM node:24-bookworm-slim AS build
WORKDIR /projet/site
COPY site/package*.json ./
RUN npm ci
COPY site/ ./
COPY musee/web/ /projet/musee/web/
COPY musee/rendus/ /projet/musee/rendus/
RUN npm test && npm run build && test -s dist/visite/manifeste.json

FROM nginxinc/nginx-unprivileged:stable-alpine
COPY --from=build /projet/site/dist/ /usr/share/nginx/html/
EXPOSE 8080
