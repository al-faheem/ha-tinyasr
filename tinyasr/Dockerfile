# Base image per CPU architecture. The supervisor passes BUILD_ARCH as a build
# arg, so build.yaml is no longer needed (it is deprecated for apps).
ARG BUILD_ARCH=amd64

# The recognizer library, built from a pinned commit of github.com/dkaraush/tinyasr.
FROM rust:1-slim-bookworm AS library
ARG TINYASR_COMMIT=39021c5372df3d311c9968583c60331e03ab097b
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates
WORKDIR /build
# Source only: the repository also holds over 1 GB of models.
RUN git init -q . \
 && git remote add origin https://github.com/dkaraush/tinyasr.git \
 && git sparse-checkout set --no-cone /src /include /Cargo.toml /LICENSE /README.md \
 && git fetch -q --depth 1 --filter=blob:none origin "$TINYASR_COMMIT" \
 && git checkout -q FETCH_HEAD \
 && cargo rustc --release --lib --features c-api --crate-type cdylib

FROM ghcr.io/home-assistant/${BUILD_ARCH}-base-debian:bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN python3 -m venv /app/venv
ENV PATH="/app/venv/bin:$PATH"
RUN pip3 install --no-cache-dir wyoming==1.8.0 "numpy<2.3" "aiohttp>=3.11,<4"

COPY get_models.py /tmp/
RUN python3 /tmp/get_models.py && rm /tmp/get_models.py

COPY --from=library /build/target/release/libtinyasr.so /build/LICENSE ./
COPY src/ .
COPY rootfs/ /
RUN chmod a+x /etc/s6-overlay/s6-rc.d/*/run

ARG BUILD_VERSION
ARG BUILD_ARCH
LABEL io.hass.version=${BUILD_VERSION} io.hass.arch="${BUILD_ARCH}" io.hass.type="addon"

EXPOSE 10320 8099
ENTRYPOINT ["/init"]
