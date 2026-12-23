FROM docker.io/library/caddy:2-alpine@sha256:fc9cbc100585871d18d4e451cca7021785c90a7006087427ae5ceb3e4efe6424
COPY . /srv/
USER 10001
CMD ["caddy", "file-server", "--root", "/srv", "--listen", ":8080"]
