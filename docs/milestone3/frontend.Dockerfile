# Serve Food4Thought's static pages and assets through Nginx.
# The same public origin proxies API and documentation requests to FastAPI.
FROM nginx:1.28-alpine
COPY frontend/ /usr/share/nginx/html/app/
COPY docs/milestone3/nginx.conf /etc/nginx/conf.d/default.conf
