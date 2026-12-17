FROM python:3.13-slim-bookworm

# ping, ps/pgrep, ssh/scp, convert: usati dagli script .sh
# fonts-dejavu-core: il font cercato da render_panel.py e header.py
RUN apt-get update && apt-get install -y --no-install-recommends \
      fonts-dejavu-core imagemagick iputils-ping openssh-client procps tzdata \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Gli script fanno "source setup.sh": qui e' vuoto, perche' la
# configurazione arriva dalle variabili d'ambiente del container.
RUN : > setup.sh \
 && printf '%s\n' \
      'Host *' \
      '  IdentityFile /ssh/kobo_key' \
      '  IdentitiesOnly yes' \
      '  UserKnownHostsFile /ssh/known_hosts' \
      '  BatchMode yes' \
      '  ConnectTimeout 10' \
      '  ServerAliveInterval 15' \
      '  ServerAliveCountMax 3' \
      > /etc/ssh/ssh_config.d/kobo.conf

CMD ["./docker_loop.sh"]
