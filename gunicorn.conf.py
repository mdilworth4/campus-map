"""Gunicorn config for campus-map."""

bind = "127.0.0.1:4300"
workers = 2
timeout = 60
accesslog = "-"
errorlog = "-"
