import os
import traceback
from datetime import datetime
from typing import List, Dict, Any

from moodleAPI import MoodleAPI
from pocketbase.PocketBaseCollection import PocketBaseCollection
from pocketbase.PocketBaseException import PocketBaseException


class CourseArticleService:
	
	def __init__(self, sdo_url: str = "https://sdo.sut.ru/"):
		self.api = MoodleAPI(sdo_url)
		self.articles_collection = PocketBaseCollection(
			domain="pocketbase.sdo.sut.works",
			name="articles"
		)
		self.article_resources_collection = PocketBaseCollection(
			domain="pocketbase.sdo.sut.works",
			name="article_resources"
		)
		self.courses_collection = PocketBaseCollection(
			domain="pocketbase.sdo.sut.works",
			name="course"
		)
		
	def login_by_credentials(self, username: str, password: str):
		self.api.login(
		    username=username,
		    password=password
		)
	
	def login_by_token(self, token: str):
		self.api.token = token
	
	def save_all_articles(self, course_id: int):
		self._create_course_if_not_exist(course_id)
		all_modules = []
		for item in self.api.get_course_json(course_id=course_id):
			for module in item["modules"]:
				all_modules.append(module)

		module_by_id = self._index_by_pk(all_modules, "id")
		pages_response = self.api.get_course_json_with_html_content(course_id=course_id)
		exist_ids = [page["coursemodule"] for page in pages_response["pages"]]
		# exist_ids_filter = " || ".join([f"id = '{exist_id}'" for exist_id in exist_ids])
		# exist_ids_in_db_response = self.articles_collection.get_list(filter=exist_ids_filter, size=10000)
		# exist_ids_in_db = [item["id"] for item in exist_ids_in_db_response.items]
		# not_exist_ids_in_db = list(set(exist_ids_in_db) - set(exist_ids))
		missed_ids = list(set(module_by_id.keys()) - set(exist_ids))
		for page in pages_response["pages"]:
			try:
				self.articles_collection.get_by_id(record_id=str(page["coursemodule"]))
				record_exist = True
			except PocketBaseException:
				record_exist = False
			
			try:
				if not record_exist:
					self.articles_collection.create(data={
						"id": page["coursemodule"],
						"title": page["name"],
						"content": page["content"],
						"course": page["course"],
						"origin_updated": datetime.fromtimestamp(page["timemodified"]).isoformat()
					})
					
					content_files = page.get("contentfiles", [])
					for content_file in content_files:
						try:
							self._save_article_resource(data={
								"article": page["coursemodule"],
								"filename": content_file["filename"],
								"origin_fil_url": content_file["fileurl"],
								"filesize": content_file["filesize"],
								"origin_updated": datetime.fromtimestamp(content_file["timemodified"]).isoformat(),
								"mimetype": content_file["mimetype"],
							}, file_url=content_file["fileurl"])
						except PocketBaseException as e:
							traceback.print_exception(e)
							print(f"{content_file=}")
							continue
			except PocketBaseException as e:
				traceback.print_exception(e)
				print(f"{page=}")
				continue
		for missed_id in missed_ids:
			module = module_by_id[missed_id]
			if module["modname"] == "resource":
				try:
					self.articles_collection.create(data={
						"id": module["id"],
						"title": module["name"],
						"content": None,
						"course": course_id
					})
				except PocketBaseException as e:
					print(f"{module=}")
					traceback.print_exception(e)
				content_files = module.get("contents", [])
				for content_file in content_files:
					try:
						self._save_article_resource(data={
							"article": missed_id,
							"filename": content_file["filename"],
							"origin_fil_url": content_file["fileurl"],
							"filesize": content_file["filesize"],
							"origin_updated": datetime.fromtimestamp(content_file["timemodified"]).isoformat(),
							"mimetype": content_file["mimetype"],
							"origin_created": datetime.fromtimestamp(content_file["timecreated"]).isoformat(),
							"moodle_userid": content_file["userid"],
							"author": content_file["author"]
						}, file_url=content_file["fileurl"])
					except PocketBaseException as e:
						print(f"{content_file=}")
						traceback.print_exception(e)

	
	def _save_article_resource(self, data: dict, file_url: str):
		try:
			file_path = self._download_to_temp(url=file_url)
			self.article_resources_collection.create(
				data=data,
				files={
					"resource": open(file_path, "rb")
				}
			)
			os.remove(file_path)
		except Exception as e:
			print(f"{data=}")
			traceback.print_exception(e)
			raise e
	
	def _create_course_if_not_exist(self, course_id: int):
		try:
			record = self.courses_collection.get_by_id(record_id=str(course_id))
		except PocketBaseException as e:
			record = None
		if record is None:
			self.courses_collection.create(data={
				"id": course_id,
				"name": ""
			})
			
	def _download_to_temp(self, url: str):
		return self.api.download_resource(url=url)
	
	@staticmethod
	def _index_by_pk(items: List[Dict[str, Any]], pk: str) -> Dict[Any, Dict[str, Any]]:
		"""
		Convert list of dicts to dict indexed by primary key.

		Raises KeyError if pk is missing in any item.
		"""
		return {item[pk]: item for item in items}
