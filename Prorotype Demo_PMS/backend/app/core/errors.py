"""Error format (design 04 §2): every error body is {code, message} (+ `fields` {field: message} for form errors).
401 AUTH, 403 PM-xx / DEMO, 404 NOT_FOUND, 409 BR-xx.y / DR-xx / TR / DEMO, 422 VALIDATION, 500 SERVER. Messages in Vietnamese."""
import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    status = 409

    def __init__(self, code: str, message: str, fields: dict[str, str] | None = None):
        super().__init__(f'{code}: {message}')
        self.code, self.message = code, message
        self.fields = fields or None          # {field: message} so a form shows each error under its input


class AuthError(AppError):
    status = 401

    def __init__(self, message: str = 'Chưa đăng nhập hoặc phiên đã hết hạn'):
        super().__init__('AUTH', message)


class Forbidden(AppError):
    status = 403


class RuleError(AppError):
    """A business rule (BR-xx.y or DR-xx) blocks the action."""
    status = 409


class Invalid(AppError):
    """What was sent cannot be taken, e.g. a file of the wrong type or size (BR-16.7): 422, nothing is saved."""
    status = 422


class NotFound(AppError):
    status = 404

    def __init__(self, message: str = 'Không tìm thấy'):
        super().__init__('NOT_FOUND', message)


class TransitionError(AppError):
    status = 409

    def __init__(self, message: str):
        super().__init__('TR', message)


def install(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(_: Request, exc: AppError):
        body = {'code': exc.code, 'message': exc.message}
        if exc.fields:
            body['fields'] = exc.fields
        return JSONResponse(status_code=exc.status, content=body)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={'code': 'VALIDATION', 'message': 'Dữ liệu gửi lên không hợp lệ',
                                                      'detail': jsonable_encoder(exc.errors(), custom_encoder={Exception: str})})

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException):
        code = 'NOT_FOUND' if exc.status_code == 404 else f'HTTP_{exc.status_code}'
        message = {404: 'Không tìm thấy', 405: 'Phương thức không được hỗ trợ'}.get(exc.status_code, str(exc.detail))
        return JSONResponse(status_code=exc.status_code, content={'code': code, 'message': message})

    @app.exception_handler(Exception)
    async def _server(_: Request, exc: Exception):
        logging.getLogger('pms').exception('Unhandled error')
        return JSONResponse(status_code=500, content={'code': 'SERVER', 'message': 'Lỗi hệ thống, xem log backend'})
