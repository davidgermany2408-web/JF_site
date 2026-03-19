"""Мониторинг и метрики производительности"""
import time
import logging
from typing import Dict, Any
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

logger = logging.getLogger(__name__)

# Метрики производительности
_metrics = {
    "requests_total": defaultdict(int),
    "requests_by_endpoint": defaultdict(int),
    "requests_by_status": defaultdict(int),
    "response_times": defaultdict(list),
    "errors_by_endpoint": defaultdict(int),
    "errors_by_type": defaultdict(int),
}


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware для сбора метрик производительности"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Начало измерения времени
        start_time = time.time()
        
        # Путь endpoint
        path = request.url.path
        
        # Исключаем health checks и статические файлы из метрик
        exclude_paths = ["/health", "/", "/favicon.ico", "/metrics"]
        if any(path.startswith(exclude) for exclude in exclude_paths):
            return await call_next(request)
        
        try:
            # Выполняем запрос
            response = await call_next(request)
            
            # Время выполнения
            process_time = time.time() - start_time
            
            # Статус код
            status_code = response.status_code
            
            # Обновляем метрики
            _metrics["requests_total"]["total"] += 1
            _metrics["requests_by_endpoint"][path] += 1
            _metrics["requests_by_status"][status_code] += 1
            
            # Сохраняем время выполнения (максимум 1000 записей на endpoint)
            if len(_metrics["response_times"][path]) < 1000:
                _metrics["response_times"][path].append(process_time)
            else:
                # Оставляем только последние 1000
                _metrics["response_times"][path] = _metrics["response_times"][path][-1000:]
            
            # Логируем медленные запросы (>1 секунда)
            if process_time > 1.0:
                logger.warning(
                    f"Slow request: {request.method} {path} took {process_time:.2f}s "
                    f"(status: {status_code})"
                )
            
            # Логируем ошибки
            if status_code >= 400:
                _metrics["errors_by_endpoint"][path] += 1
                _metrics["errors_by_type"][status_code] += 1
                logger.warning(
                    f"Error request: {request.method} {path} "
                    f"(status: {status_code}, time: {process_time:.2f}s)"
                )
            
            # Добавляем заголовок с временем выполнения
            response.headers["X-Process-Time"] = str(round(process_time, 4))
            
            return response
            
        except Exception as e:
            # Обработка исключений
            process_time = time.time() - start_time
            _metrics["errors_by_endpoint"][path] += 1
            _metrics["errors_by_type"]["exception"] += 1
            logger.error(
                f"Exception in request: {request.method} {path} "
                f"(time: {process_time:.2f}s, error: {str(e)})",
                exc_info=True
            )
            raise


def get_metrics() -> Dict[str, Any]:
    """Получить текущие метрики"""
    metrics = {}
    
    # Общее количество запросов
    metrics["requests_total"] = dict(_metrics["requests_total"])
    
    # Запросы по endpoint (топ 20)
    requests_by_endpoint = dict(_metrics["requests_by_endpoint"])
    metrics["requests_by_endpoint"] = dict(
        sorted(requests_by_endpoint.items(), key=lambda x: x[1], reverse=True)[:20]
    )
    
    # Запросы по статус кодам
    metrics["requests_by_status"] = dict(_metrics["requests_by_status"])
    
    # Среднее время выполнения по endpoint
    avg_response_times = {}
    for endpoint, times in _metrics["response_times"].items():
        if times:
            avg_response_times[endpoint] = {
                "avg": sum(times) / len(times),
                "min": min(times),
                "max": max(times),
                "p95": sorted(times)[int(len(times) * 0.95)] if len(times) > 0 else 0,
                "count": len(times)
            }
    metrics["avg_response_times"] = dict(
        sorted(avg_response_times.items(), key=lambda x: x[1]["avg"], reverse=True)[:20]
    )
    
    # Ошибки по endpoint
    metrics["errors_by_endpoint"] = dict(
        sorted(_metrics["errors_by_endpoint"].items(), key=lambda x: x[1], reverse=True)[:20]
    )
    
    # Ошибки по типу
    metrics["errors_by_type"] = dict(_metrics["errors_by_type"])
    
    return metrics


def reset_metrics():
    """Сбросить метрики (для тестирования)"""
    global _metrics
    _metrics = {
        "requests_total": defaultdict(int),
        "requests_by_endpoint": defaultdict(int),
        "requests_by_status": defaultdict(int),
        "response_times": defaultdict(list),
        "errors_by_endpoint": defaultdict(int),
        "errors_by_type": defaultdict(int),
    }
