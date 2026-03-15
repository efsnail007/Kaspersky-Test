from fastapi import FastAPI

from app.api.routes.report import router as report_router


def create_app() -> FastAPI:
    """Создает и настраивает экземпляр FastAPI-приложения."""

    app = FastAPI(title="Kaspersky Test")
    app.include_router(report_router)
    return app


app = create_app()
