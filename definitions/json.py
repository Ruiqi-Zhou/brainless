from typing import Dict, Union, List, Any

JsonObject = Dict[str, Any]
JsonArray = List[JsonObject]
JsonRoot = Union[JsonObject, JsonArray]
