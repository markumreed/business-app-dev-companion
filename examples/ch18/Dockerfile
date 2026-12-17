# Kestrel Ridge expense application (fictional), v1.7: one image for staging and
# production. The two differ only in the settings and volumes given to `docker run`.

# Python 3.12 on Debian, pinned by its digest: the same base image on every build
ARG BASE=sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
FROM python:3.12-slim@${BASE}

# A user without privileges runs the application; it writes only /data and /backups
RUN useradd --system --no-create-home expenses \
    && mkdir /data /backups && chown expenses /data /backups
WORKDIR /app
COPY requirements.txt .
# As root only while building: the image is the application's own environment
RUN pip install --no-cache-dir --root-user-action=ignore --require-hashes \
    -r requirements.txt
COPY expense_app/ expense_app/
COPY policies/ policies/

USER expenses
ENV PYTHONUNBUFFERED=1 EXPENSE_POLICY=/app/policies \
    EXPENSE_DB=/data/expenses.db EXPENSE_BACKUP_DIR=/backups
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD ["python", "-c", \
    "import urllib.request as u; u.urlopen('http://127.0.0.1:8080/health', timeout=4)"]
CMD ["python", "-m", "expense_app.serve"]
