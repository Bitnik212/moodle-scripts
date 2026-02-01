from io import TextIOWrapper
from typing import Optional, TextIO

import requests

from pocketbase.PocketBaseException import PocketBaseException
from pocketbase.PocketBasePagedResponse import PocketBasePagedResponse


class PocketBaseCollection:
	
	def __init__(self, domain: str, name: str, token: Optional[str] = None, secret_token: Optional[str] = None):
		if domain.count('/') > 0:
			domain = domain.replace("https://", "").replace("/", "")
		self._base_url = f"https://{domain}/api/collections/{name}/records"
		self._headers = {}
		if token is not None:
			self._headers.update({
				"Authorization": f"Bearer {token}"
			})
		if secret_token is not None:
			self._headers.update({
				"YCF-Token": secret_token
			})
		
	def get_by_id(self, record_id: str, expand: Optional[str] = None, fields: Optional[str] = None) -> Optional[dict]:
		params = {}
		if expand is not None:
			params.update({
				"expand": expand
			})
		if fields is not None:
			params.update({
				"fields": fields
			})
		response = requests.get(url=f"{self._base_url}/{record_id}", params=params, headers=self._headers)
		response_json = response.json()
		if response.status_code == 200:
			return response_json
		else:
			raise PocketBaseException(response_json["message"])
		
	def get_list(self, page: int = 1, size: int = 10, filter: Optional[str] = None, sort: Optional[str] = None, expand: Optional[str] = None) -> PocketBasePagedResponse:
		params = {}
		if page is not None:
			params.update({
				"page": page
			})
		if size is not None:
			params.update({
				"perPage": size
			})
		if filter is not None:
			params.update({
				"filter": filter
			})
		if sort is not None:
			params.update({
				"sort": sort
			})
		if expand is not None:
			params.update({
				"expand": expand
			})
		response = requests.get(url=self._base_url, params=params, headers=self._headers)
		response_json = response.json()
		if response.status_code == 200:
			return PocketBasePagedResponse(**response_json)
		else:
			raise PocketBaseException(response_json["message"])
	
	def create(self, data: dict, files: Optional[dict] = None) -> dict:
		if files is None:
			response = requests.post(url=self._base_url, json=data, headers=self._headers)
		else:
			response = requests.post(url=self._base_url, data=data, files=files, headers=self._headers)
		response_json = response.json()
		if response.status_code == 200:
			return response_json
		else:
			raise PocketBaseException(response_json["message"])
	
	def update(self, record_id: str, data: dict) -> dict:
		response = requests.patch(url=f"{self._base_url}/{record_id}", json=data, headers=self._headers)
		response_json = response.json()
		if response.status_code == 200:
			return response_json
		else:
			raise PocketBaseException(response_json["message"])
	
	def delete(self, record_id: str):
		response = requests.delete(url=f"{self._base_url}/{record_id}", headers=self._headers)
		return response.status_code == 204
