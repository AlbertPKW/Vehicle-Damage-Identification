FROM public.ecr.aws/lambda/python:3.13
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

COPY pyproject.toml uv.lock ./
RUN uv pip install --system -r <(uv export --format requirements-txt)
#RUN pip install onnxruntime keras-image-helper==0.0.2

COPY vehicle_classifier_mobilenet_v2.onnx.data .
COPY vehicle_classifier_mobilenet_v2.onnx .
COPY lambda_function.py .

CMD ["lambda_function.lambda_handler"]