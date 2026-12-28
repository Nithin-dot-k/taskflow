# ==========================================
# STAGE 1: Build the Angular static files
# ==========================================
FROM node:20-alpine AS build

WORKDIR /app

# 1. Copy package files and install dependencies
COPY package*.json ./
RUN npm install

# 2. Copy the rest of the frontend source code and compile
COPY . .
RUN npm run build

# ==========================================
# STAGE 2: Serve the compiled files with Nginx
# ==========================================
FROM nginx:alpine

# 1. Copy custom Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 2. Copy compiled Angular artifacts from Stage 1 into Nginx public directory
# (Modern Angular outputs to dist/frontend/browser)
COPY --from=build /app/dist/frontend/browser /usr/share/nginx/html

# 3. Expose port 80
EXPOSE 80

# 4. Start Nginx
CMD ["nginx", "-g", "daemon off;"]