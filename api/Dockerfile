# Start with official Node.js image
FROM node:20-slim

# Set working directory
WORKDIR /app

# Copy package files first
COPY package*.json .

# Install dependencies
RUN npm install

# Copy the rest of the code
COPY . .

# Create uploads folder
RUN mkdir -p uploads

# Expose port 3000
EXPOSE 3000

# Start the server
CMD ["node", "server.js"]