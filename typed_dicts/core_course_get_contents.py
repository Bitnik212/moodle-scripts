from typing import TypedDict, List, Optional
from typing_extensions import NotRequired


class CourseModuleContent(TypedDict):
    type: str
    filename: str
    filepath: str
    filesize: int
    fileurl: str
    timemodified: int
    sortorder: int

    # optional / sometimes missing
    timecreated: NotRequired[Optional[int]]
    mimetype: NotRequired[str]
    isexternalfile: NotRequired[bool]
    userid: NotRequired[int]
    author: NotRequired[str]
    license: NotRequired[str]


class CourseModuleContentsInfo(TypedDict):
    filescount: int
    filessize: int
    lastmodified: int
    mimetypes: List[str]
    repositorytype: str


class CourseModule(TypedDict):
    id: int
    name: str
    instance: int
    contextid: int
    visible: int
    uservisible: bool
    visibleoncoursepage: int
    modicon: str
    modname: str  # page, label, quiz, resource
    modplural: str
    indent: int
    onclick: str
    afterlink: Optional[str]
    customdata: str
    noviewlink: bool
    completion: int
    downloadcontent: int
    dates: List
    groupmode: int

    # optional (depends on module type)
    url: NotRequired[str]
    description: NotRequired[str]
    contents: NotRequired[List[CourseModuleContent]]
    contentsinfo: NotRequired[CourseModuleContentsInfo]


class CourseSection(TypedDict):
    id: int
    name: str
    visible: int
    summary: str
    summaryformat: int
    section: int
    hiddenbynumsections: int
    uservisible: bool
    modules: List[CourseModule]
