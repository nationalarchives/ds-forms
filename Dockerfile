ARG IMAGE=ghcr.io/nationalarchives/tna-python
ARG IMAGE_TAG=1

FROM "$IMAGE":"$IMAGE_TAG"

ENV NPM_BUILD_COMMAND=compile
ARG CONTAINER_IMAGE
ENV CONTAINER_IMAGE="$CONTAINER_IMAGE"
ARG BUILD_VERSION
ENV BUILD_VERSION="$BUILD_VERSION"

# Install ICU library for word counting with BreakIterator
USER root
# hadolint ignore=DL3008,DL3009
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3-icu pkg-config=1.8.1-4 libicu-dev=76.1-4 g++=4:14.2.0-1 build-essential=12.12
USER "${USER_UID}:${USER_GID}"

# Copy in the application code
COPY --chown="${USER_UID}:${USER_GID}" . .

# Install dependencies
RUN tna-build

# Remove build dependencies and clean up apt cache after installing ICU library
USER root
RUN apt-get remove -y --purge pkg-config libicu-dev g++ build-essential && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*
USER "${USER_UID}:${USER_GID}"

# Copy in the static assets from TNA Frontend
RUN mkdir /app/app/static/assets; \
    cp -r /app/node_modules/@nationalarchives/frontend/nationalarchives/assets/* /app/app/static/assets

# Delete source files
RUN rm -fR /app/src

# Clean up build dependencies
RUN tna-clean

# Run the application
CMD ["tna-wsgi", "main:app"]
