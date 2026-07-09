from starlette.middleware.base import BaseHTTPMiddleware
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-logger")

class LogRequestsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        log = f"method: {request.method}, path: {request.url.path}, status_code: {response.status_code}, time: {process_time:.4f}s"
        logger.info(log)
        return response
    