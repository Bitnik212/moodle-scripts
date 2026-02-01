from http.client import HTTPException


class PocketBaseException(HTTPException):
	
	def __init__(self, message: str):
		self.message = message
		
	def __str__(self):
		return f"Error on handle PocketBase request. Reason: {self.message}"
