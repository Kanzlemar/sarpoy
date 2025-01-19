#!/bin/bash
cd /app/app
alembic upgrade head
python generate_sitemap.py
cd /app
pm2-runtime start ecosystem.config.json