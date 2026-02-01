import os
from dataclasses import dataclass, asdict
from typing import Optional

import requests

ENV = os.environ.get

@dataclass
class User:
	id: Optional[str]
	email: str
	emailVisibility: Optional[bool]
	verified: Optional[bool]
	is_premium: Optional[bool]
	username: str
	first_name: str
	last_name: Optional[str]
	language_code: str
	photo_url: str

@dataclass
class UserWithPassword(User):
	password: str
	passwordConfirm: str

@dataclass
class Record:
	collectionId: str
	collectionName: str
	created: str
	updated: str

@dataclass
class PocketBaseUser(Record, User):
	email: Optional[str]

@dataclass
class LoginResponse:
	token: str
	user: PocketBaseUser


class PocketBaseAuth:
	def __init__(self, url: str):
		self.POCKETBASE_URL = url

	def login(self, identity: str, password: str, raise_for_status: bool = True) -> Optional[LoginResponse]:
		response = requests.post(
			f"{self.POCKETBASE_URL}/api/collections/users/auth-with-password",
			json={
				"identity": identity,
				"password": password
			}
		)
		if raise_for_status:
			response.raise_for_status()
		if response.status_code != 200:
			return None
		response_json = response.json()
		return LoginResponse(
			token=response_json["token"],
			user=PocketBaseUser(**response_json["record"])
		)
	
	def sign_up(self, user: UserWithPassword, raise_for_status: bool = True) -> Optional[PocketBaseUser]:
		response = requests.post(
            f"{self.POCKETBASE_URL}/api/collections/users/records",
            json=asdict(user)
        )
		if raise_for_status:
			response.raise_for_status()
		if response.status_code != 200:
			return None
		response_json: dict = response.json()
		if response_json.get("email", None) is None:
			response_json.update({
				"email": None
			})
		return PocketBaseUser(**response_json)
	
	def auth_refresh(self, token: str, raise_for_status: bool = True) -> Optional[LoginResponse]:
		response = requests.post(
			f"{self.POCKETBASE_URL}/api/collections/users/auth-refresh",
			headers={
				"Authorization": f"Bearer {token}"
			}
		)
		if raise_for_status:
			response.raise_for_status()
		if response.status_code != 200:
			return None
		response_json = response.json()
		return LoginResponse(
			token=response_json["token"],
			user=PocketBaseUser(**response_json["record"])
		)
	