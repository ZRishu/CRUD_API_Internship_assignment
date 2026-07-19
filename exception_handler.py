from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

def exception_handlers(app: FastAPI):

    @app.exception_handler(RequestValidationError)
    def validation_exception_handler(req: Request, ex: RequestValidationError):
        return JSONResponse(
            status_code=400,
            content={
                "error": f"title is null or empty"
            }
        )