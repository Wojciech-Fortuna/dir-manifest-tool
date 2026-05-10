FROM docker.io/almalinux/9-base:9.7-20260330 AS builder

ARG PYTHON_VERSION=3.13.3

RUN dnf -y install \
    gcc \
    make \
    openssl-devel \
    bzip2-devel \
    libffi-devel \
    zlib-devel \
    xz-devel \
    wget \
    tar \
    gzip \
    && dnf clean all

RUN wget https://www.python.org/ftp/python/${PYTHON_VERSION}/Python-${PYTHON_VERSION}.tgz \
    && tar -xzf Python-${PYTHON_VERSION}.tgz \
    && cd Python-${PYTHON_VERSION} \
    && ./configure --prefix=/opt/python3.13 --enable-optimizations \
    && make -j"$(nproc)" \
    && make install


FROM docker.io/almalinux/9-base:9.7-20260330

RUN dnf -y install \
    openssl-libs \
    bzip2-libs \
    libffi \
    zlib \
    xz-libs \
    && dnf clean all

COPY --from=builder /opt/python3.13 /opt/python3.13

ENV PATH="/opt/python3.13/bin:${PATH}"

WORKDIR /app

COPY src/dir_manifest.py /app/dir_manifest.py

ENTRYPOINT ["python3.13", "/app/dir_manifest.py"]
