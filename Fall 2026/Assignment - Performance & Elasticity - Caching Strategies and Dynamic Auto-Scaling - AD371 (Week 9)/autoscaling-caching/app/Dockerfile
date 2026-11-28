FROM node:22-alpine

WORKDIR /app
COPY package*.json ./
RUN npm install --omit=dev
COPY server.js ./
COPY compute-worker.js ./

ENV NODE_ENV=production
EXPOSE 3000
CMD ["npm", "start"]
