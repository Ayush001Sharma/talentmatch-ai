# ==============================================================================
# Stage 1: Base & Dependencies
# ==============================================================================
FROM node:20-alpine AS base

WORKDIR /app

# Copy package.json and install dependencies
COPY package.json package-lock.json* ./
# We use npm install. In a real environment, you might use npm ci.
RUN npm install

# ==============================================================================
# Stage 2: Development Mode
# ==============================================================================
FROM base AS dev
# Copy the rest of the application
COPY . .
# Expose Vite's default port
EXPOSE 5173
# Start Vite development server
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]

# ==============================================================================
# Stage 3: Builder for Production
# ==============================================================================
FROM base AS builder
COPY . .
RUN npm run build

# ==============================================================================
# Stage 4: Production Mode (Nginx)
# ==============================================================================
FROM nginx:alpine AS prod
# Copy built assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
