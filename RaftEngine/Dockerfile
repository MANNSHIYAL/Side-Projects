FROM python:3.11-slim

# Install vim and clean up cache to save space
RUN apt-get update && apt-get install -y \
    vim \
    && rm -rf /var/lib/apt/lists/*

COPY .vimrc /root/.vimrc

# Set the working directory inside the container
WORKDIR /src

# Keep the container running indefinitely so you can exec into it
CMD ["tail", "-f", "/dev/null"]
