from dataclasses import dataclass
from email import policy
from email.parser import BytesParser
from uuid import UUID

from starlette.requests import Request

from themis.hermes.catalog import MAX_BYTES

MAX_REQUEST_BYTES = MAX_BYTES + 16 * 1024


@dataclass(frozen=True)
class Upload:
    source_id: UUID
    source_version: str
    dry_run: bool
    data: bytes


async def read_body(request: Request) -> bytearray | None:
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_REQUEST_BYTES:
            return None
        body.extend(chunk)
    return body


def parse_upload(content_type: str, body: bytearray) -> Upload:
    if (
        not content_type.isascii()
        or len(content_type) > 256
        or any(ord(char) < 32 for char in content_type)
    ):
        raise ValueError
    message = BytesParser(policy=policy.default).parsebytes(
        b"Content-Type: " + content_type.encode("ascii") + b"\r\n\r\n" + body
    )
    if message.defects or not message.is_multipart() or message.get_boundary() is None:
        raise ValueError
    fields: dict[str, bytes] = {}
    for part in message.iter_parts():
        if (
            part.defects
            or part.is_multipart()
            or part.get_content_disposition() != "form-data"
            or part.get("Content-Transfer-Encoding") is not None
        ):
            raise ValueError
        name = part.get_param("name", header="content-disposition")
        payload = part.get_payload(decode=True)
        if (
            name not in {"file", "source_id", "source_version", "dry_run"}
            or name in fields
            or not isinstance(payload, bytes)
            or (name != "file" and len(payload) > 64)
        ):
            raise ValueError
        fields[name] = payload
    if len(fields) != 4 or fields["dry_run"] not in {b"true", b"false"}:
        raise ValueError
    return Upload(
        UUID(fields["source_id"].decode("ascii")),
        fields["source_version"].decode("ascii"),
        fields["dry_run"] == b"true",
        fields["file"],
    )
