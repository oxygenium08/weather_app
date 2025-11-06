import json
import time
import logging

logger = logging.getLogger(__name__)

class LoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        logger.info(
            json.dumps({
                "event": "request_start",
                "method": request.method,
                "path": request.path,
                "ip": request.META.get('REMOTE_ADDR'),
            })
        )

        try:
            response = self.get_response(request)
        except Exception as e:
            logger.error(
                json.dumps({
                    "event": "request_error",
                    "method": request.method,
                    "path": request.path,
                    "error": str(e),
                })
            )
            raise

        duration = round(time.time() - start, 3)
        logger.info(
            json.dumps({
                "event": "request_end",
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration_s": duration,
            })
        )
        return response
