from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from dify_plugin.file.file import File
from notify_to_cisco_webex import Webex, WebexConfig

class CiscoWebexTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        token = self.runtime.credentials.get("api_key")
        dst = tool_parameters["dst"]
        if tool_parameters["is_markdown"]:
            msg_format = "markdown"
        else:
            msg_format = "text"
        message = tool_parameters["message"]
        if "proxy" in tool_parameters:
            proxy = tool_parameters["proxy"]
        else:
            proxy = None

        try:
            cfg = WebexConfig(
                token=token,
                dst=dst,
                msg_format=msg_format,
                timeout=5.0,
                insecure=False,
                verbose=False,
                proxy=proxy,
            )

            client = Webex(cfg)
            response = client.send(message=message)
            result = "success"
        except Exception as e:
            message = f"{str(e)}"
            result = "fail"

        yield self.create_text_message(message)
        yield self.create_json_message(
            {
                "msg_format": msg_format,
                "message": message,
                "proxy": proxy,
                "result": result,
                "dst": dst,
            }
        )
