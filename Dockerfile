FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
WORKDIR /opt/aeris
RUN groupadd --gid 10001 aeris && useradd --uid 10001 --gid 10001 --create-home aeris
COPY requirements.txt constraints-linux-py312.txt requirements-linux-x86_64-py312.lock ./
ARG TARGETARCH
RUN if [ "$TARGETARCH" = "amd64" ]; then \
      python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r requirements-linux-x86_64-py312.lock; \
    else \
      python -m pip install --no-cache-dir -r requirements.txt -c constraints-linux-py312.txt; \
    fi && python -m pip check
COPY --chown=aeris:aeris app.py VERSION LICENSE ./
COPY --chown=aeris:aeris src/ src/
COPY --chown=aeris:aeris research/ research/
COPY --chown=aeris:aeris scripts/telemetry_backup.py scripts/telemetry_backup.py
COPY --chown=aeris:aeris .streamlit/ .streamlit/
RUN mkdir -p data && chown aeris:aeris data
USER aeris
EXPOSE 8501 8080
CMD ["python","-m","streamlit","run","app.py","--server.address=0.0.0.0","--server.headless=true"]
