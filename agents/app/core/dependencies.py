from fastapi import Request


def get_llm_client(request: Request):
    return request.app.state.llm_client


def get_config(request: Request):
    return request.app.state.config
