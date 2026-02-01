from urllib.parse import unquote, urlparse
from pathlib import Path
from typing import Optional, List

import requests
import logging

from typed_dicts.core_course_get_contents import CourseSection
from typed_dicts.mod_page_get_pages_by_courses import ModPageGetPagesByCoursesResponse

log = logging.getLogger("MoodleAPI")
log.setLevel(logging.DEBUG)


class MoodleAPI:
    """
    MoodleAPI

    A class that provides methods for interacting with the Moodle API.

    Attributes:
        config (ConfigParser): The configuration parser object.
        url (str): The URL of the Moodle instance.
        session (Session): The requests session object.
        requestHeader (dict): The headers for the requests.
        token (str): The authentication token.
        userid (str): The user ID.

    Methods:
        __init__(config_file: str) -> None:
            Initializes the MoodleAPI object.

        login(username: str, password: str) -> bool:
            Logs in to the Moodle instance.

        get_site_info() -> dict:
            Retrieves site information from the Moodle instance.

        get_popup_notifications(user_id: str) -> dict:
            Retrieves popup notifications for a user.

        popup_notification_acknowledge(user_id: str) -> dict:
            Acknowledges popup notifications for a user.

        _post(arg0: str, user_id: str) -> dict:
            Sends a POST request to the Moodle API.

    Example:
        ```python
        api = MoodleAPI()
        api.login("username", "password")
        site_info = api.get_site_info()
        print(site_info)
        ```
    """

    def __init__(self, moodle_url: str):
        self.url = moodle_url
        self.session = requests.Session()
        self.requestHeader = {
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 7.1.1; Moto G Play Build/NPIS26.48-43-2; wv) AppleWebKit/537.36"
                + " (KHTML, like Gecko) Version/4.0 Chrome/71.0.3578.99 Mobile Safari/537.36 MoodleMobile"
            ),
            "Content-Type": "application/x-www-form-urlencoded",
        }
        self.session.headers.update(self.requestHeader)
        self.token = None
        self.userid = None

    def login(self, username, password):
        """
        login(self, username: str, password: str) -> bool:
            Logs in to the Moodle instance using the provided username and password.
            Sets the token for the MoodleAPI object.
        """
        login_data = {
            "username": username,
            "password": password,
            "service": "moodle_mobile_app",
        }
        response = self.session.post(f"{self.url}login/token.php", data=login_data)
        if "token" in response.text and "privatetoken" in response.text:
            log.info("Login successful")
            response_json = response.json()
            self.token = response_json["token"]
            return True
        else:
            log.error("Login failed")
            return False

    def get_site_info(self):
        """
        get_site_info(self) -> dict:
            Retrieves site information from the Moodle instance.
        """
        if self.token is None:
            log.error("Token not set. Please login first.")
            return None
        wsfunction = "core_webservice_get_site_info"
        params = {
            "wstoken": self.token,
            "wsfunction": wsfunction,
            "moodlewsrestformat": "json",
        }
        response = self.session.post(
            f"{self.url}webservice/rest/server.php", params=params
        )
        self.userid = response.json()["userid"]
        return response.json()

    def get_popup_notifications(self, user_id):
        """
        Retrieves popup notifications for a user.
        """
        return self._post("message_popup_get_popup_notifications", useridto=user_id)

    def popup_notification_unread_count(self, user_id):
        """
        Retrieves the number of unread popup notifications for a user.
        """
        return self._post("message_popup_get_unread_popup_notification_count", useridto=user_id)
    
    def get_course_json(self, course_id: int) -> List[CourseSection]:
        return self._post("core_course_get_contents", courseid=course_id)
    
    def get_course_json_with_html_content(self, course_id: int) -> ModPageGetPagesByCoursesResponse:
        return self._post("mod_page_get_pages_by_courses", **{"courseids[0]": course_id})
    
    def download_resource(self, url: str, filename: Optional[str] = None, parent_path: Optional[Path] = None):
        if self.token is None:
            log.error("Token not set. Please login first.")
            return None
        
        parsed_url = urlparse(url)
        
        if not url.count("pluginfile.php"):
            raise Exception(f"Downloading from {parsed_url.path} not supported")
        
        if parent_path is None:
            parent_path = Path()
        
        if filename is None:
            filename = parsed_url.path.split("/")[-1]
            filename = unquote(filename)
        
        response = self.session.get(url, params={"token": self.token})
        
        if filename.split(".")[1] in ["html"]:
            response_content = response.text.encode("cp1251")
        else:
            response_content = response.content
        
        with open(parent_path / filename, "wb") as writer:
            writer.write(response_content)
        return parent_path / filename
    
    def _call(self, func_name, **kwargs):
        return self._post(func_name, **kwargs)

    def _post(self, wsfunction: str, **kwargs):
        """
        Sends a POST request to the Moodle API with an given wsfunction and user ID.
        """
        if self.token is None:
            log.error("Token not set. Please login first.")
            return None
        
        
        params = {
            "wstoken": self.token,
            "wsfunction": wsfunction,
            "moodlewsrestformat": "json",
        }
        params.update(**kwargs)
        log.info("→ %s %s", "POST", f"{self.url}webservice/rest/server.php")
        response = self.session.post(
            f"{self.url}webservice/rest/server.php", params=params
        )
        return response.json()
