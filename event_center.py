import dataclasses
from typing import Callable, Dict, List, Any, Optional

EventName = str
EventData = Any
UserInfo = Any
EventListener = Callable[[EventName, EventData, Optional[UserInfo]], None]


class EventCenter:

    @dataclasses.dataclass
    class EventListenerInfo:
        listener: EventListener
        user_info: Optional[UserInfo]

    _listener_dict: Dict[EventName, List[EventListenerInfo]]

    def __init__(self):
        self._listener_dict = {}

    def add_event_listener(self, event_name: EventName, listener: EventListener, user_info: Optional[UserInfo] = None) -> EventListenerInfo:
        listener_list = self._listener_dict.get(event_name)
        if listener_list is None:
            listener_list = []
            self._listener_dict[event_name] = listener_list
        listener_info = EventCenter.EventListenerInfo(listener=listener, user_info=user_info)
        listener_list.append(listener_info)
        return listener_info

    def remove_event_listener(self, event_name: EventName, listener: EventListenerInfo) -> None:
        listener_list = self._listener_dict.get(event_name)
        if listener_list is not None and listener in listener_list:
            listener_list.remove(listener)

    def fire_event_sync(self, event_name: EventName, data: EventData) -> None:
        listener_list = self._listener_dict.get(event_name)
        if listener_list is not None:
            for listener_info in listener_list:
                # try:
                listener_info.listener(event_name, data, listener_info.user_info)
                # except Exception as e:
                #     print(f"Error in event listener for {event_name}: {e}")


event_center = EventCenter()
