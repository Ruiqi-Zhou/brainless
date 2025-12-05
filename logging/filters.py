import logging
import uuid

from flask import g, Flask, request

from brainless.authorization import user_identity


class RequestContextFilter(logging.Filter):
    def filter(self, record):
        record.user_id = user_identity.user_id if user_identity else 'anonymous'  # 如果没有用户身份则为匿名
        record.ip = g.get('ip_addr', 'NO_IP')
        record.request_id = g.get('request_id', 'NO_REQUEST_ID')
        return True

    @staticmethod
    def config_app(app: Flask):
        @app.before_request
        def before_request():
            g.request_id = uuid.uuid4().hex
            g.ip_addr = request.headers.get('X-Forwarded-For', request.remote_addr)
