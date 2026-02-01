from dataclasses import dataclass
from typing import List


@dataclass
class PocketBasePagedResponse:
	page: int
	perPage: int
	totalPages: int
	totalItems: int
	items: List[dict]
