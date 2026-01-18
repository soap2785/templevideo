FROM python:3.13.9-bookworm

RUN apt-get update && apt-get install -y \
    git \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN git clone --single-branch --branch 1.2.2 https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git
WORKDIR /app/bgutil-ytdlp-pot-provider/server/
RUN npm install
RUN npx tsc

RUN pip install bgutil-ytdlp-pot-provider --root-user-action=ignore

CMD ["node", "build/main.js"]