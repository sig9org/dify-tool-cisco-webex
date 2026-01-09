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
        attachments = tool_parameters.get("attachments", [])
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

            # Prepare attachments:
            # - If an attachment is a Dify `File` instance (imported above), use its in-memory bytes
            #   and create a notify-to-cisco-webex File via the client's helper so we never touch disk.
            # - Otherwise (e.g. strings), pass through to client.send so it can handle URLs/paths.
            files_to_send = []
            for att in attachments:
                if isinstance(att, File):
                    # Use provided filename or construct a fallback name.
                    filename = att.filename or (f"file.{att.extension}" if att.extension else "file")
                    # Access the blob property which may lazily fetch bytes; do not write to disk.
                    blob = att.blob
                    mime = att.mime_type
                    # create a File recognized by the notify library (in-memory)
                    files_to_send.append(client.create_file_from_bytes(filename, blob, mime))
                else:
                    # pass strings (paths/urls) through
                    files_to_send.append(att)

            if files_to_send:
                response = client.send(message=message, files=files_to_send)
            else:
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
