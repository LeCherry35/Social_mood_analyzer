from fastapi import Request


def get_llm_client(request: Request):
    return request.app.state.llm_client


def get_config(request: Request):
    return request.app.state.config


def get_mongo_db(request: Request):
    return request.app.state.mongo_db


def get_mongo_sources_collection(request: Request):
    return request.app.state.mongo_sources_col


def get_mongo_analytics_collection(request: Request):
    return request.app.state.mongo_analytics_col


def get_mongo_collection(request: Request):
    return request.app.state.mongo_sources_col
