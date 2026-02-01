import json
import traceback
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class FunctionReturn:
	statusCode: int
	headers: dict
	body: str
	
@dataclass
class HttpMessage:
	message: str


class AbstractCloudFunction:

	CORS_HEADERS = {
		"Access-Control-Allow-Origin": "*",
		"Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
		"Access-Control-Allow-Headers": "*",
	}
	
	NOT_IMPLEMENTED_ERROR = FunctionReturn(
		statusCode=501,
		headers=CORS_HEADERS,
		body=json.dumps(asdict(HttpMessage(
			message="Method not implemented"
		)))
	)
	
	def __init__(self, headers: Optional[dict] = None):
		if headers is not None:
			self.default_headers.update(headers)
		else:
			self.default_headers = self.CORS_HEADERS
		self.default_headers.update({
			"Content-Type": "application/json"
		})
	
	def handle(self, event, context) -> dict:
		method = event['httpMethod']
		try:
			if method == 'OPTIONS':
				return asdict(self._options(event, context))
			if method == "POST":
				return asdict(self._post(event, context))
			if method == "GET":
				return asdict(self._get(event, context))
			if method == "DELETE":
				return asdict(self._delete(event, context))
			return asdict(FunctionReturn(
				statusCode=502,
				headers=self.default_headers,
				body=json.dumps(asdict(HttpMessage(
					message="Method not allowed"
				)))
			))
		except Exception as e:
			traceback.print_exc()
			return asdict(FunctionReturn(
				statusCode=500,
				headers=self.default_headers,
				body=json.dumps(asdict(HttpMessage(
					message=f"Error on handle request: {str(e)}"
				)))
			))
	
	def _options(self, event, context) -> FunctionReturn:
		return FunctionReturn(
			statusCode=204,
			headers=self.default_headers,
			body=""
		)
	
	def _post(self, event, context) -> FunctionReturn:
		return self.NOT_IMPLEMENTED_ERROR
	
	def _get(self, event, context) -> FunctionReturn:
		return self.NOT_IMPLEMENTED_ERROR
	
	def _delete(self, event, context) -> FunctionReturn:
		return self.NOT_IMPLEMENTED_ERROR
	