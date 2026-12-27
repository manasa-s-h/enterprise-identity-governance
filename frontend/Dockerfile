# Stage 1: Build the React application
FROM node:22-alpine AS build

WORKDIR /app

# Copy dependency files
COPY package*.json ./

# Install exact dependencies from package-lock.json
RUN npm ci

# Copy frontend source code
COPY . .

# Create production build
RUN npm run build


# Stage 2: Serve the application using Nginx
FROM nginx:alpine

# Copy production build into Nginx
COPY --from=build /app/dist /usr/share/nginx/html

# Frontend container port
EXPOSE 80

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]
