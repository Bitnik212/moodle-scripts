from typing import TypedDict, List, Optional


class PageContentFile(TypedDict):
    filename: str
    filepath: str
    filesize: int
    fileurl: str
    timemodified: int
    mimetype: str
    isexternalfile: bool


class CoursePage(TypedDict):
    id: int
    coursemodule: int
    course: int
    name: str
    intro: str
    introformat: int
    introfiles: List
    section: int
    visible: bool
    groupmode: int
    groupingid: int
    lang: Optional[str]

    content: str
    contentformat: int
    contentfiles: List[PageContentFile]

    legacyfiles: int
    legacyfileslast: Optional[int]
    display: int
    displayoptions: str
    revision: int
    timemodified: int


class ModPageGetPagesByCoursesResponse(TypedDict):
    pages: List[CoursePage]
